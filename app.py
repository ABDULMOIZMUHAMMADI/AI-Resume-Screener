import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from core_engine import (
    extract_text_from_pdf,
    extract_skills,
    calculate_semantic_score,
    analyze_skill_gap,
    calculate_resume_quality_score,
    predict_domain,
    simulate_recruiter_perspective,
    get_market_demand,
    get_career_roadmap,
    suggest_rewrites,
    save_analysis,
    INDUSTRY_DOMAINS,
    TECHNICAL_SKILLS
)

# ---------------------------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Recruitment Intelligence Platform",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Styling & Design System
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    .main {
        background-color: #f8fafc;
    }
    
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 3em;
        font-weight: 600;
        background: linear-gradient(135deg, #2563eb 0%, #1e40af 100%);
        color: white;
        border: none;
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);
    }
    
    .card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
        border-left: 5px solid #2563eb;
    }
    
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #1e293b;
    }
    
    .metric-label {
        font-size: 0.85rem;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    .sidebar-title {
        font-size: 1.2rem;
        font-weight: 700;
        color: #1e3a5f;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Navigation Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/rocket.png", width=60)
    st.markdown('<p class="sidebar-title">Recruitment Intel AI</p>', unsafe_allow_html=True)
    
    mode = st.radio(
        "⚡ Select Operation Mode",
        ["Traditional ATS", "Domain Intelligence", "Resume Intelligence"],
        help="Switch between different AI analysis workflows."
    )
    
    st.markdown("---")
    st.subheader("🔥 Market Demand Intelligence")
    demand = get_market_demand()
    st.write("**Trending Now:**")
    st.write(", ".join([f"`{s}`" for s in demand['trending_skills']]))
    
    with st.expander("Salary Ranges (Avg)"):
        for d, s in demand['salary_ranges'].items():
            st.write(f"**{d}:** {s}")

    st.markdown("---")
    st.subheader("💡 Suggestions & Features")
    st.info("""
    **Pro Tips:**
    - Use 'Domain Intelligence' to see how you rank against industry standards.
    - 'Resume Intelligence' detects your career path automatically.
    - AI-Powered Semantic matching understands *context*, not just keywords.
    """)

# ---------------------------------------------------------------------------
# Functions for Visuals
# ---------------------------------------------------------------------------
def plot_radar_chart(scores, categories):
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=scores,
        theta=categories,
        fill='toself',
        line_color='#2563eb',
        fillcolor='rgba(37, 99, 235, 0.3)'
    ))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=False,
        margin=dict(l=40, r=40, t=20, b=20),
        height=300
    )
    return fig

def plot_score_gauge(score):
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Match Confidence", 'font': {'size': 18}},
        gauge = {
            'axis': {'range': [None, 100], 'tickwidth': 1},
            'bar': {'color': "#2563eb"},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "#e2e8f0",
            'steps': [
                {'range': [0, 50], 'color': '#fee2e2'},
                {'range': [50, 75], 'color': '#fef3c7'},
                {'range': [75, 100], 'color': '#dcfce7'}
            ],
        }
    ))
    fig.update_layout(height=280, margin=dict(l=20, r=20, t=50, b=20))
    return fig

# ---------------------------------------------------------------------------
# Main Application Logic
# ---------------------------------------------------------------------------
st.title(f"🚀 {mode} Workflow")

if mode == "Traditional ATS":
    st.markdown("### Compare Resume against a Job Description")
    col1, col2 = st.columns([1, 1], gap="large")
    
    with col1:
        st.subheader("📋 Target JD")
        jd_input = st.text_area("Paste Job Description", height=250, placeholder="We are looking for a Python Developer...")
        
    with col2:
        st.subheader("📄 Upload Resume")
        uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])
        
    if st.button("🚀 Analyze Match"):
        if jd_input and uploaded_file:
            with st.spinner("Semantically analyzing..."):
                res_text = extract_text_from_pdf(uploaded_file)
                score = calculate_semantic_score(res_text, jd_input)
                res_skills = extract_skills(res_text)
                jd_skills = extract_skills(jd_input)
                gap = analyze_skill_gap(res_skills["technical"], jd_skills["technical"])
                
                # Save to DB
                save_analysis(uploaded_file.name, "Traditional ATS", score, gap["matched"] + gap["missing"], ["Analysis Complete"])
                
                # Multiple Scoring Systems (Metric Cards)
                st.markdown("### 📊 Multi-Perspective Analysis")
                m_col1, m_col2, m_col3, m_col4 = st.columns(4)
                
                # Recruiter Simulation
                hr_sim = simulate_recruiter_perspective(res_text, jd_input, "HR Recruiter")
                tech_sim = simulate_recruiter_perspective(res_text, jd_input, "Technical Recruiter")
                startup_sim = simulate_recruiter_perspective(res_text, jd_input, "Startup Recruiter")
                
                m_col1.metric("ATS Score", f"{score}%")
                m_col2.metric("HR Score", f"{hr_sim['score']}%")
                m_col3.metric("Tech Score", f"{tech_sim['score']}%")
                m_col4.metric("Startup Score", f"{startup_sim['score']}%")
                
                # Visuals
                v_col1, v_col2 = st.columns([2, 1])
                with v_col1:
                    st.plotly_chart(plot_score_gauge(score), use_container_width=True)
                with v_col2:
                    st.markdown("#### 🤖 AI Recruiter Insights")
                    with st.expander("HR Perspective", expanded=True):
                        st.write(hr_sim['reasoning'])
                    with st.expander("Technical Perspective"):
                        st.write(tech_sim['reasoning'])
                    with st.expander("Startup Perspective"):
                        st.write(startup_sim['reasoning'])

                st.markdown("---")
                st.markdown("### 🔍 Skill Analysis")
                s_col1, s_col2 = st.columns(2)
                with s_col1:
                    st.markdown("#### ✅ Matched Keywords")
                    st.write(", ".join([f"`{s}`" for s in gap["matched"]]) if gap["matched"] else "No direct matches found.")
                with s_col2:
                    st.markdown("#### ❌ Missing Keywords")
                    st.write(", ".join([f"`{s}`" for s in gap["missing"]]) if gap["missing"] else "All keywords present!")
        else:
            st.warning("Please provide both JD and Resume.")

elif mode == "Domain Intelligence":
    st.markdown("### Benchmarking Resume against Industry Domains")
    col_u, col_d = st.columns([1, 1])
    
    with col_u:
        uploaded_file = st.file_uploader("Upload PDF Resume", type=["pdf"])
    with col_d:
        domain_selection = st.selectbox("Select Target Domain", list(INDUSTRY_DOMAINS.keys()))
        
    if st.button("🔍 Benchmark Domain"):
        if uploaded_file:
            res_text = extract_text_from_pdf(uploaded_file)
            res_skills = extract_skills(res_text)
            domain_skills = INDUSTRY_DOMAINS[domain_selection]
            
            # Domain Fit Calculation
            overlap = set(s.lower() for s in res_skills["technical"]) & set(s.lower() for s in domain_skills)
            fit_score = (len(overlap) / len(domain_skills)) * 100 if domain_skills else 0
            
            # Metrics
            st.markdown(f"## {domain_selection} Readiness: **{int(fit_score)}%**")
            
            l_col, r_col = st.columns([1, 1])
            with l_col:
                # Radar Chart for multi-domain comparison
                all_domains = list(INDUSTRY_DOMAINS.keys())
                domain_scores = []
                for d in all_domains:
                    d_skills = INDUSTRY_DOMAINS[d]
                    d_overlap = set(s.lower() for s in res_skills["technical"]) & set(s.lower() for s in d_skills)
                    d_score = (len(d_overlap) / len(d_skills)) * 100 if d_skills else 0
                    domain_scores.append(d_score)
                
                st.plotly_chart(plot_radar_chart(domain_scores, all_domains), use_container_width=True)
            
            with r_col:
                st.subheader("📈 Industry Compatibility")
                gap = analyze_skill_gap(res_skills["technical"], domain_skills)
                st.success(f"**Top Strength:** {', '.join(gap['matched'][:3])}")
                st.error(f"**Critical Gap:** {', '.join(gap['missing'][:3])}")
                
                st.info("**Suggested Certifications:** " + (
                    "AWS Certified Developer" if "aws" in gap["missing"] else "Google Data Analytics" if "data science" in domain_selection.lower() else "CKA" if "kubernetes" in gap["missing"] else "CompTIA Security+"
                ))

elif mode == "Resume Intelligence":
    st.markdown("### Automated Resume Evaluation & Quality Scoring")
    uploaded_file = st.file_uploader("Upload PDF Resume", type=["pdf"], key="res_intel")
    
    if st.button("🧠 Extract Intelligence"):
        if uploaded_file:
            res_text = extract_text_from_pdf(uploaded_file)
            res_skills = extract_skills(res_text)
            auto_domain = predict_domain(res_skills["technical"] + res_skills["soft"])
            feedback = get_resume_feedback(res_text)
            
            # Overall Score
            q_data = calculate_resume_quality_score(res_text)
            quality_score = q_data["overall_score"]
            feedback = q_data["feedback"]
            
            st.markdown(f"### Detected Domain: **{auto_domain}**")
            
            m1, m2, m3 = st.columns(3)
            m1.metric("Quality Score", f"{quality_score}%")
            m2.metric("Tech Skills", len(res_skills["technical"]))
            m3.metric("Word Count", q_data["word_count"])
            
            st.markdown("---")
            cc1, cc2 = st.columns(2)
            with cc1:
                st.markdown("#### 📝 Resume Feedback")
                for item in feedback:
                    st.warning(f"• {item}")
                if not feedback:
                    st.success("✨ Your resume formatting looks industry-standard!")
            
            with cc2:
                st.markdown("#### ✨ Rewrite Suggestions")
                rewrites = suggest_rewrites(res_text)
                for r in rewrites:
                    st.info(f"**Instead of:** {r['before']} → **Try:** {r['after']}")

            st.markdown("---")
            st.markdown("#### 🗺️ Career Intelligence Roadmap")
            roadmap = get_career_roadmap(auto_domain, res_skills["technical"]) # using current skills to suggest more
            for step in roadmap:
                st.markdown(f"- **{step['step']}** ({step['type']})")
                st.caption(f"Resource: [View Guide]({step['resource']})")
                
            st.markdown("#### 🛠️ Skill Extraction")
            st.write(" ".join([f"`{s}`" for s in res_skills["technical"]]))
            
            # Save to DB
            save_analysis(uploaded_file.name, auto_domain, quality_score, res_skills["technical"], feedback)
            
            st.markdown("#### 🎯 Suggested Roles")
            roles = {
                "AI/ML": ["ML Engineer", "AI Research Scientist", "Data Scientist"],
                "Frontend": ["Frontend Dev", "React Specialist", "UI Engineer"],
                "Backend": ["Backend Dev", "Systems Architect", "API Engineer"],
                "DevOps": ["Cloud Architect", "SRE", "DevOps Engineer"],
                "Data Science": ["Data Scientist", "Analyst", "ML Op"],
            }.get(auto_domain, ["Consultant", "Project Manager", "Developer"])
            
            st.write(" | ".join([f"**{r}**" for r in roles]))

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #64748b; font-size: 0.8rem;'>"
    "AI-Powered Recruitment Intelligence Platform © 2026<br>"
    "Advanced Semantic Analysis · Industry Benchmarking · Career Insights"
    "</div>",
    unsafe_allow_html=True
)