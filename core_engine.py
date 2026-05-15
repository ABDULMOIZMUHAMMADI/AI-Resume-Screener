import re
import os
import json
import sqlite3
import spacy
import torch
import PyPDF2
from typing import List, Dict, Any, Tuple
from dotenv import load_dotenv
from spacy.matcher import Matcher
from spacy.matcher import Matcher

# Initial configuration
load_dotenv()

# Gemini AI Configuration (Safe Extraction)
try:
    from google import genai
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    if GEMINI_API_KEY:
        client = genai.Client(api_key=GEMINI_API_KEY)
    else:
        client = None
except Exception as e:
    print(f"Notice: AI Client skipped or failed: {e}")
    client = None

# ---------------------------------------------------------------------------
# Global NLP Models
# ---------------------------------------------------------------------------
try:
    nlp = spacy.load("en_core_web_sm")
except:
    os.system("python -m spacy download en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

# Removed semantic_model to prevent Windows forrtl error
semantic_model = None

# ---------------------------------------------------------------------------
# Skill Bank
# ---------------------------------------------------------------------------
TECHNICAL_SKILLS = [
    "python", "java", "c++", "javascript", "typescript", "ruby", "php", "go", "rust", "swift", "kotlin",
    "html", "css", "react", "angular", "vue", "next.js", "node.js", "express", "django", "flask", "fastapi",
    "spring boot", "asp.net", "laravel", "sql", "postgresql", "mongodb", "redis", "elasticsearch", "mysql",
    "docker", "kubernetes", "aws", "azure", "gcp", "terraform", "ansible", "jenkins", "git", "ci/cd",
    "machine learning", "deep learning", "nlp", "computer vision", "tensorflow", "pytorch", "scikit-learn",
    "pandas", "numpy", "matplotlib", "seaborn", "tableau", "power bi", "hadoop", "spark", "kafka",
    "unity", "unreal engine", "figma", "sketch", "adobe xd", "photoshop", "illustrator"
]

SOFT_SKILLS = [
    "leadership", "communication", "teamwork", "problem solving", "critical thinking", "time management",
    "adaptability", "creativity", "emotional intelligence", "collaboration", "negotiation", "conflict resolution",
    "project management", "agile", "scrum", "kanban", "presentation", "public speaking"
]

# ---------------------------------------------------------------------------
# Core Logic
# ---------------------------------------------------------------------------
def extract_text_from_pdf(pdf_file) -> str:
    text = ""
    try:
        pdf_file.seek(0)
        reader = PyPDF2.PdfReader(pdf_file)
        for page in reader.pages:
            content = page.extract_text()
            if content: text += content + "\n"
        print(f"DEBUG: Extracted {len(text)} chars.")
    except Exception as e:
        print(f"DEBUG: PDF Error: {e}")
    return text.strip()

def extract_skills(text: str) -> Dict[str, List[str]]:
    if not text: return {"technical": [], "soft": []}
    txt = text.lower()
    found_tech = [s.title() for s in TECHNICAL_SKILLS if re.search(rf"\b{re.escape(s)}\b", txt)]
    found_soft = [s.title() for s in SOFT_SKILLS if re.search(rf"\b{re.escape(s)}\b", txt)]
    return {"technical": sorted(list(set(found_tech))), "soft": sorted(list(set(found_soft)))}

def init_db():
    try:
        conn = sqlite3.connect("recruitment_intel.db")
        cursor = conn.cursor()
        cursor.execute("CREATE TABLE IF NOT EXISTS analysis_history (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, resume_name TEXT, domain TEXT, score FLOAT, skills TEXT, feedback TEXT)")
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"DB Init Error: {e}")

init_db()

def calculate_resume_quality_score(text: str) -> Dict[str, Any]:
    feedback = []
    txt = text.lower()
    if len(text.split()) < 200: feedback.append("Resume too short.")
    if "email" not in txt: feedback.append("Missing email.")
    if not any(k in txt for k in ["github", "linkedin", "portfolio"]): feedback.append("Missing professional links.")
    
    score = 100 - (len(feedback) * 15)
    return {"overall_score": max(5, score), "feedback": feedback}

def calculate_semantic_score(resume_text: str, jd_text: str = None) -> float:
    if not resume_text: return 0.0
    if not jd_text: return float(calculate_resume_quality_score(resume_text)["overall_score"])
    return 50.0

def analyze_skill_gap(cand_skills: List[str], req_skills: List[str]) -> Dict[str, List[str]]:
    c = set(s.lower() for s in cand_skills)
    r = set(s.lower() for s in req_skills)
    return {"matched": sorted([s.title() for s in (c & r)]), "missing": sorted([s.title() for s in (r - c)])}

def get_gemini_insights(resume_text: str) -> Dict[str, Any]:
    quality = calculate_resume_quality_score(resume_text or "")
    fallback = {
        "overall_score": quality["overall_score"],
        "total_issues": len(quality["feedback"]) or 1,
        "categories": {
            "content": {
                "score": 50, 
                "items": [{
                    "name": "API Key Missing", 
                    "issue_count": 1, 
                    "description": "The system requires a Google Gemini API key to run deep analysis.",
                    "verdict_title": "Setup Required",
                    "details": "Please create a .env file with GEMINI_API_KEY to activate full AI feedback.",
                    "offending_bullets": []
                }]
            },
            "sections": {"score": 50, "items": []},
            "ats_essentials": {"score": 50, "items": []},
            "hr_red_flags": {"score": 50, "items": []},
            "discrimination": {"score": 100, "items": []},
            "seniority": {"score": 50, "items": []},
            "tailoring": {"score": 0, "items": []}
        }
    }

    if not client or not resume_text: return fallback

    prompt = f"""You are an enterprise applicant tracking system and expert executive resume reviewer (specifically mimicking the Enhancv Resume Checker). 
Evaluate the following resume and return a STRICT JSON object only.
CRITICAL RULES:
1. DO NOT simply copy the example scores or example item arrays. You MUST generate unique, realistic, and dynamic scores between 0 and 100 based entirely on the provided resume text.
2. Evaluate their Tech Stack, professional summary, experience metrics, formatting, and any gaps.
3. You MUST deeply populate the "items" array for EVERY SINGLE CATEGORY ("content", "sections", "ats_essentials", "hr_red_flags", "discrimination", "seniority", "tailoring"). Do not leave any array empty unless it is completely flawless in that category. Generate realistic feedback.
4. If there are no issues for a sub-item, "issue_count" should be 0, "verdict_title" should be "Great!" or "Good job!", "details" should explicitly praise it, and "offending_bullets" should be an empty list [].

For EACH item within a category, use this detailed structure:
{{
  "name": "Quantifying Impact",
  "issue_count": 3,
  "description": "A good resume shows the impact you've made in previous roles. Quantify that impact, and recruiters are far more likely to invite you in.",
  "verdict_title": "Oh, no!", 
  "details": "Your experience section lacks quantifiable achievements from previous positions you've held.",
  "offending_bullets": [
    "Built automated data preprocessing and analytics pipelines for internal datasets"
  ]
}}

JSON STRUCTURE TO RETURN (Ensure it matches this exact shape, but POPULATE the items dynamically based on their tech stack and experience):
{{
  "overall_score": <Dynamic Number 0-100>,
  "total_issues": <Dynamic total number of issues>,
  "categories": {{
    "content": {{
       "score": <Dynamic Number 0-100>,
       "items": [
         // Populate with dynamically calculated items like ATS Parse Rate, Quantifying Impact, Tech Stack alignment, Repetition, etc.
       ]
    }},
    "sections": {{ "score": <Dynamic Number 0-100>, "items": [/* POPULATE WITH REAL ISSUES */] }},
    "ats_essentials": {{ "score": <Dynamic Number 0-100>, "items": [/* POPULATE WITH REAL ISSUES */] }},
    "hr_red_flags": {{ "score": <Dynamic Number 0-100>, "items": [/* POPULATE WITH REAL ISSUES */] }},
    "discrimination": {{ "score": <Dynamic Number 0-100>, "items": [/* POPULATE WITH REAL ISSUES */] }},
    "seniority": {{ "score": <Dynamic Number 0-100>, "items": [/* POPULATE WITH REAL ISSUES */] }},
    "tailoring": {{ "score": <Dynamic Number 0-100>, "items": [/* POPULATE WITH REAL ISSUES */] }}
  }}
}}

Analyze this resume:
{resume_text[:6000]}
"""
    
    try:
        response = client.models.generate_content(model="gemini-1.5-flash", contents=prompt).text.strip()
        if response.startswith("```json"): response = response[7:-3].strip()
        elif response.startswith("```"): response = response[3:-3].strip()
        parsed_response = json.loads(response)
        
        # -------------------------------------------------------------
        # Deterministic ATS Scoring Logic
        # -------------------------------------------------------------
        total_issues_global = 0
        total_category_scores = 0
        valid_categories = 0
        
        for cat_key, cat_data in parsed_response.get("categories", {}).items():
            cat_issues = 0
            # Sum up every single issue found in this specific category
            for item in cat_data.get("items", []):
                cat_issues += int(item.get("issue_count", 0))
                
            # Algorithm: Base 100%, minus 15% severity for each flaw identified
            cat_score = max(10, 100 - (cat_issues * 15))
            
            cat_data["score"] = cat_score
            total_category_scores += cat_score
            total_issues_global += cat_issues
            valid_categories += 1
            
        # Compile global scores mathematically
        if valid_categories > 0:
            parsed_response["overall_score"] = int(total_category_scores / valid_categories)
        else:
            parsed_response["overall_score"] = 50
            
        parsed_response["total_issues"] = total_issues_global
        
        return parsed_response

    except Exception as e:
        print(f"AI Error: {e}")
        return fallback

def get_market_demand():
    return {"trending_skills": ["AI", "Cloud", "DevOps"], "high_demand_roles": ["Engineer", "Analyst"]}

def predict_domain(skills):
    return "General" # Simple for now
