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
        self.set_x(self.l_margin)
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(20, 20, 20)
        self.ln(3)
        self.cell(self.epw, 6, _clean(title.upper()), new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(60, 60, 60)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(2)

    def body_line(self, text: str, bold: bool = False, size: float = 10, height: float = 5):
        self.set_x(self.l_margin)
        self.set_font("Helvetica", "B" if bold else "", size)
        self.multi_cell(self.epw, height, _clean(text), new_x="LMARGIN", new_y="NEXT")


def generate_ats_pdf(
    resume: TailoredResume,
    full_name: str,
    contact_line: str,
) -> bytes:
    pdf = ATSResumePDF(format="A4")
    pdf.set_margins(left=14, top=12, right=14)
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()

    # Header: Candidate Name & Contact Info
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(pdf.epw, 8, _clean(full_name.strip() or "Candidate Name"), align="C", new_x="LMARGIN", new_y="NEXT")

    if contact_line.strip():
        pdf.set_font("Helvetica", "", 9.5)
        pdf.set_text_color(70, 70, 70)
        pdf.multi_cell(pdf.epw, 5, _clean(contact_line.strip()), align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_text_color(20, 20, 20)

    # 1. Professional Summary
    pdf.section_header("Professional Summary")
    pdf.body_line(resume.professional_summary)

    # 2. Education
    if resume.education:
        pdf.section_header("Education")
        for edu in resume.education:
            score_txt = f" | {edu.score}" if edu.score else ""
            pdf.body_line(f"{edu.degree} - {edu.institution} ({edu.duration_or_year}{score_txt})", bold=True)

    # 3. Technical Skills
    pdf.section_header("Technical Skills")
    for cat in resume.categorized_skills:
        pdf.body_line(f"{cat.category_name}: {', '.join(cat.skills)}")

    # 4. Projects
    if resume.projects:
        pdf.section_header("Projects")
        for proj in resume.projects:
            tech_str = " | ".join(proj.tech_stack)
            pdf.body_line(f"{proj.title} ({tech_str})", bold=True, size=10.5, height=5.5)
            for bullet in proj.bullet_points:
                pdf.body_line(f"  - {bullet}")
            pdf.ln(1.5)

    # 5. Experience
    if resume.experience:
        pdf.section_header("Experience")
        for exp in resume.experience:
            pdf.body_line(f"{exp.role} - {exp.organization} ({exp.duration})", bold=True, size=10.5, height=5.5)
            for bullet in exp.bullet_points:
                pdf.body_line(f"  - {bullet}")
            pdf.ln(1.5)

    # 6. Certifications
    if resume.certifications:
        pdf.section_header("Certifications & Simulations")
        for cert in resume.certifications:
            pdf.body_line(f"  - {cert}")

    return bytes(pdf.output())