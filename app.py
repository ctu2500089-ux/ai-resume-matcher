import streamlit as st
from matcher import extract_text_from_pdf, analyze_match
from report import generate_pdf_report

st.set_page_config(page_title="AI Resume vs. JD Matcher", layout="wide")

st.title("AI Resume vs. Job Description Matcher")
st.write(
    "Upload your resume PDF and paste a job description to get an ATS-style "
    "match score, skill gap breakdown, and a downloadable PDF report."
)

col1, col2 = st.columns(2)

with col1:
    st.subheader("1. Upload Resume (PDF)")
    uploaded_pdf = st.file_uploader("Choose your resume PDF", type=["pdf"])

with col2:
    st.subheader("2. Paste Job Description")
    jd_text = st.text_area(
        "Paste the full job description here",
        height=220,
        placeholder="e.g., Looking for an AI/ML Intern proficient in Python, Pandas, Scikit-Learn, FastAPI, Git...",
    )

if st.button("Analyze Match", type="primary"):
    if not uploaded_pdf:
        st.warning("Please upload your resume PDF first.")
    elif not jd_text.strip():
        st.warning("Please paste a job description to compare against.")
    else:
        with st.spinner("Analyzing resume against job description..."):
            resume_text = extract_text_from_pdf(uploaded_pdf)
            if not resume_text:
                st.error(
                    "Could not extract text from this PDF. "
                    "Make sure it is a text-based PDF (not a scanned image)."
                )
            else:
                results = analyze_match(resume_text, jd_text)

                st.divider()
                m1, m2, m3 = st.columns(3)
                m1.metric("Overall Match Score", f"{results['hybrid_score']}%")
                m2.metric("Skill Overlap Score", f"{results['semantic_score']}%")
                m3.metric("Keyword Match (TF-IDF)", f"{results['tfidf_score']}%")
                st.progress(min(results["hybrid_score"] / 100.0, 1.0))

                res_col1, res_col2 = st.columns(2)
                with res_col1:
                    st.subheader("Matched Skills")
                    if results["matched_skills"]:
                        st.success(", ".join(results["matched_skills"]))
                    else:
                        st.info("No exact skills from the core list matched yet.")

                with res_col2:
                    st.subheader("Missing Skills (Add if you know them)")
                    if results["missing_skills"]:
                        st.error(", ".join(results["missing_skills"]))
                    else:
                        st.success("Great! No missing skills detected from the core list.")

                st.subheader("Top Missing JD Keywords / Phrases")
                if results["top_jd_keywords"]:
                    st.write(", ".join(f"`{kw}`" for kw in results["top_jd_keywords"]))
                else:
                    st.write("Your resume already covers the top terms in this job description.")

                # Downloadable PDF report
                pdf_bytes = generate_pdf_report(results, filename=uploaded_pdf.name)
                st.download_button(
                    label="Download PDF Gap-Analysis Report",
                    data=pdf_bytes,
                    file_name="resume_gap_analysis_report.pdf",
                    mime="application/pdf",
                )