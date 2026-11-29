from fpdf import FPDF
from app.schemas import TailoredResume


def _clean(text: str) -> str:
    if not text:
        return ""
    replacements = {
        "\u2013": "-",   # en-dash –
        "\u2014": "--",  # em-dash —
        "\u2018": "'",   # left single quote
        "\u2019": "'",   # right single quote
        "\u201c": '"',   # left double quote
        "\u201d": '"',   # right double quote
        "\u2022": "-",   # bullet •
        "\u2026": "...", # ellipsis …
    }
    for bad, good in replacements.items():
        text = text.replace(bad, good)
    return text.encode("latin-1", "replace").decode("latin-1")


class ATSResumePDF(FPDF):
    def section_header(self, title: str):
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(20, 20, 20)
        self.ln(3)
        self.cell(0, 6, _clean(title.upper()), ln=True)
        self.set_draw_color(60, 60, 60)
        self.line(self.get_x(), self.get_y(), 200, self.get_y())
        self.ln(2)


def generate_ats_pdf(
    resume: TailoredResume,
    full_name: str,
    contact_line: str,
) -> bytes:
    pdf = ATSResumePDF(format="A4")
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()

    # Header: Candidate Name & Contact Info
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 8, _clean(full_name.strip() or "Candidate Name"), ln=True, align="C")

    if contact_line.strip():
        pdf.set_font("Helvetica", "", 9.5)
        pdf.set_text_color(70, 70, 70)
        pdf.cell(0, 5, _clean(contact_line.strip()), ln=True, align="C")

    pdf.set_text_color(20, 20, 20)

    # 1. Professional Summary
    pdf.section_header("Professional Summary")
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 5, _clean(resume.professional_summary))

    # 2. Education
    if resume.education:
        pdf.section_header("Education")
        for edu in resume.education:
            pdf.set_font("Helvetica", "B", 10)
            score_txt = f" | {edu.score}" if edu.score else ""
            pdf.multi_cell(0, 5, _clean(f"{edu.degree} - {edu.institution} ({edu.duration_or_year}{score_txt})"))

    # 3. Technical Skills
    pdf.section_header("Technical Skills")
    for cat in resume.categorized_skills:
        pdf.set_font("Helvetica", "B", 10)
        pdf.write(5, _clean(f"{cat.category_name}: "))
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 5, _clean(", ".join(cat.skills)))

    # 4. Projects
    if resume.projects:
        pdf.section_header("Projects")
        for proj in resume.projects:
            pdf.set_font("Helvetica", "B", 10.5)
            tech_str = " | ".join(proj.tech_stack)
            pdf.multi_cell(0, 5.5, _clean(f"{proj.title} ({tech_str})"))
            pdf.set_font("Helvetica", "", 10)
            for bullet in proj.bullet_points:
                pdf.multi_cell(0, 5, _clean(f"  - {bullet}"))
            pdf.ln(1.5)

    # 5. Experience
    if resume.experience:
        pdf.section_header("Experience")
        for exp in resume.experience:
            pdf.set_font("Helvetica", "B", 10.5)
            pdf.multi_cell(0, 5.5, _clean(f"{exp.role} - {exp.organization} ({exp.duration})"))
            pdf.set_font("Helvetica", "", 10)
            for bullet in exp.bullet_points:
                pdf.multi_cell(0, 5, _clean(f"  - {bullet}"))
            pdf.ln(1.5)

    # 6. Certifications
    if resume.certifications:
        pdf.section_header("Certifications & Simulations")
        pdf.set_font("Helvetica", "", 10)
        for cert in resume.certifications:
            pdf.multi_cell(0, 5, _clean(f"  - {cert}"))

    return bytes(pdf.output())