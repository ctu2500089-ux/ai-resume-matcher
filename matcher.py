import re
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

COMMON_SKILLS = {
    "python", "java", "c", "c++", "javascript", "html", "css", "sql",
    "pandas", "numpy", "matplotlib", "seaborn", "scikit-learn", "sklearn",
    "tensorflow", "pytorch", "fastapi", "flask", "django", "streamlit",
    "faiss", "rag", "nlp", "machine learning", "deep learning", "data science",
    "data analysis", "git", "github", "docker", "linux", "rest api", "power bi",
    "tableau", "excel", "mongodb", "mysql", "postgresql", "opencv", "llm"
}


def extract_text_from_pdf(uploaded_file) -> str:
    """Extract plain text from all pages of an uploaded PDF."""
    reader = PdfReader(uploaded_file)
    pages_text = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages_text).strip()


def clean_text(text: str) -> str:
    """Normalize whitespace and strip non-alphanumeric noise."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9+#.\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def extract_skills(text: str) -> set:
    """Find matching skills from the curated list using word boundaries."""
    lowered = text.lower()
    found = set()
    for skill in COMMON_SKILLS:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"
        if re.search(pattern, lowered):
            found.add(skill)
    return found


def analyze_match(resume_text: str, jd_text: str) -> dict:
    """Compute TF-IDF cosine similarity and skill gap between resume and JD."""
    cleaned_resume = clean_text(resume_text)
    cleaned_jd = clean_text(jd_text)

    if not cleaned_resume or not cleaned_jd:
        return {
            "hybrid_score": 0.0,
            "tfidf_score": 0.0,
            "semantic_score": 0.0,
            "matched_skills": [],
            "missing_skills": [],
            "top_jd_keywords": [],
        }

    # Lexical Similarity (TF-IDF)
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform([cleaned_resume, cleaned_jd])
    tfidf_sim = float(cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0])
    tfidf_score = round(tfidf_sim * 100, 1)

    # Skill Gap Analysis
    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(jd_text)
    matched_skills = sorted(resume_skills & jd_skills)
    missing_skills = sorted(jd_skills - resume_skills)

    # Skill overlap ratio as a secondary score for report.py compatibility
    skill_score = round((len(matched_skills) / len(jd_skills)) * 100, 1) if jd_skills else tfidf_score
    hybrid_score = round((0.6 * tfidf_score) + (0.4 * skill_score), 1)

    # Top missing JD terms
    feature_names = vectorizer.get_feature_names_out()
    jd_vector = tfidf_matrix[1].toarray()[0]
    resume_vector = tfidf_matrix[0].toarray()[0]
    missing_terms = [
        (feature_names[i], jd_vector[i])
        for i in range(len(feature_names))
        if jd_vector[i] > 0 and resume_vector[i] == 0
    ]
    missing_terms.sort(key=lambda x: x[1], reverse=True)
    top_jd_keywords = [term for term, _ in missing_terms[:10]]

    return {
        "hybrid_score": hybrid_score,
        "tfidf_score": tfidf_score,
        "semantic_score": skill_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "top_jd_keywords": top_jd_keywords,
    }