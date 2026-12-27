from datetime import datetime
from fpdf import FPDF


def _safe_text(text: str) -> str:
    """Keep text Latin-1 safe for built-in Helvetica PDF fonts."""
    return text.encode("latin-1", errors="replace").decode("latin-1")


def generate_pdf_report(results: dict, filename: str = "resume.pdf") -> bytes:
    """Generate a clean PDF gap-analysis report and return raw bytes."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Header
    pdf.set_font("helvetica", "B", 18)
    pdf.cell(0, 10, _safe_text("AI Resume vs. JD Gap Analysis Report"), new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("helvetica", "", 10)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    pdf.cell(
        0,
        7,
        _safe_text(f"Resume: {filename}   |   Generated: {timestamp}"),
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(5)

    # Score Summary
    pdf.set_font("helvetica", "B", 13)
    pdf.cell(0, 8, "Match Score Breakdown", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "", 11)
    pdf.cell(0, 7, f"Hybrid Overall Score: {results['hybrid_score']}%", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, f"Skill Overlap Score: {results['semantic_score']}%", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, f"Lexical Match (TF-IDF): {results['tfidf_score']}%", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    # Matched Skills
    pdf.set_font("helvetica", "B", 13)
    pdf.cell(0, 8, "Matched Skills", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "", 11)
    matched = ", ".join(results["matched_skills"]) if results["matched_skills"] else "None detected"
    pdf.multi_cell(0, 7, _safe_text(matched))
    pdf.ln(4)

    # Missing Skills
    pdf.set_font("helvetica", "B", 13)
    pdf.cell(0, 8, "Missing Skills (Priority Gaps)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "", 11)
    missing = ", ".join(results["missing_skills"]) if results["missing_skills"] else "No major gaps detected"
    pdf.multi_cell(0, 7, _safe_text(missing))
    pdf.ln(4)

    # Top Missing JD Keywords
    pdf.set_font("helvetica", "B", 13)
    pdf.cell(0, 8, "Top Missing JD Keywords / Phrases", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "", 11)
    keywords = ", ".join(results["top_jd_keywords"]) if results["top_jd_keywords"] else "All top terms covered"
    pdf.multi_cell(0, 7, _safe_text(keywords))

    return bytes(pdf.output())