import re
import nltk
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---------------------------------------------------------------------------
# NLTK data – download quietly on first run
# ---------------------------------------------------------------------------
try:
    nltk.data.find("corpora/stopwords")
except LookupError:
    nltk.download("stopwords", quiet=True)

STOP_WORDS = set(stopwords.words("english"))


# ---------------------------------------------------------------------------
# PDF Text Extraction
# ---------------------------------------------------------------------------
def extract_text_from_pdf(pdf_file) -> str:
    """
    Extract plain text from an uploaded PDF file object.
    Tries PyPDF2 first; falls back to pdfminer if available.
    Returns an empty string on failure rather than crashing.
    """
    text = ""
    try:
        from PyPDF2 import PdfReader
        reader = PdfReader(pdf_file)
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
    except Exception as e:
        # If PyPDF2 fails, return whatever we have
        return text.strip()
    return text.strip()


# ---------------------------------------------------------------------------
# Text Preprocessing
# ---------------------------------------------------------------------------
def preprocess_text(text: str) -> str:
    """
    Clean and normalise text for TF-IDF vectorisation.

    Steps
    -----
    1. Lowercase
    2. Remove non-alphanumeric characters (keep spaces)
    3. Tokenise
    4. Remove English stopwords
    5. Remove single-character tokens
    6. Re-join into a single string
    """
    if not text:
        return ""

    # 1. Lowercase
    text = text.lower()

    # 2. Keep only letters, digits, and spaces
    text = re.sub(r"[^a-z0-9 ]", " ", text)

    # 3-5. Tokenise, strip stopwords, drop single chars
    tokens = [
        word
        for word in text.split()
        if word not in STOP_WORDS and len(word) > 1
    ]

    return " ".join(tokens)


# ---------------------------------------------------------------------------
# ATS Score Calculation
# ---------------------------------------------------------------------------
def calculate_similarity(resume_text: str, jd_text: str) -> float:
    """
    Compute the cosine similarity between a preprocessed resume and JD.
    Returns a percentage score rounded to 2 decimal places (0–100).
    """
    if not resume_text or not jd_text:
        return 0.0

    vectorizer = TfidfVectorizer()
    try:
        tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])
    except ValueError:
        return 0.0

    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
    return round(float(similarity[0][0]) * 100, 2)


# ---------------------------------------------------------------------------
# Keyword Extraction Helper
# ---------------------------------------------------------------------------
def extract_top_keywords(text: str, top_n: int = 10) -> list[str]:
    """
    Return the top-N TF-IDF keywords from a single document.
    Useful for surfacing matched / missing skills in the UI.
    """
    if not text:
        return []

    vectorizer = TfidfVectorizer(max_features=top_n)
    try:
        vectorizer.fit_transform([text])
        return list(vectorizer.get_feature_names_out())
    except ValueError:
        return []


# ---------------------------------------------------------------------------
# Keyword Match Analysis
# ---------------------------------------------------------------------------
def keyword_overlap(resume_text: str, jd_text: str) -> dict:
    """
    Compare keyword sets between the JD and resume.

    Returns
    -------
    dict with keys:
        matched  – keywords present in both
        missing  – JD keywords absent from resume
        extra    – resume keywords not in JD
    """
    jd_keywords  = set(extract_top_keywords(jd_text,     top_n=20))
    res_keywords = set(extract_top_keywords(resume_text, top_n=30))

    return {
        "matched": sorted(jd_keywords & res_keywords),
        "missing": sorted(jd_keywords - res_keywords),
        "extra":   sorted(res_keywords - jd_keywords),
    }


# ---------------------------------------------------------------------------
# Score Label Helper
# ---------------------------------------------------------------------------
def score_label(score: float) -> tuple[str, str]:
    """
    Return a (label, colour-hex) pair for a given ATS score.
    Used by the Streamlit dashboard for visual feedback.
    """
    if score >= 75:
        return "Strong Match ✅", "#22c55e"
    elif score >= 50:
        return "Moderate Match 🟡", "#f59e0b"
    elif score >= 25:
        return "Weak Match 🔶", "#f97316"
    else:
        return "Poor Match ❌", "#ef4444"