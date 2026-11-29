from fpdf import FPDF
from app.schemas import TailoredResume


class ATSResumePDF(FPDF):
    def section_header(self, title: str):
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(20, 20, 20)
        self.ln(3)
        self.cell(0, 6, title.upper(), ln=True)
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
    pdf.cell(0, 8, full_name.strip() or "Candidate Name", ln=True, align="C")

    if contact_line.strip():
        pdf.set_font("Helvetica", "", 9.5)
        pdf.set_text_color(70, 70, 70)
        pdf.cell(0, 5, contact_line.strip(), ln=True, align="C")

    pdf.set_text_color(20, 20, 20)

    # 1. Professional Summary
    pdf.section_header("Professional Summary")
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 5, resume.professional_summary)

    # 2. Education
    if resume.education:
        pdf.section_header("Education")
        for edu in resume.education:
            pdf.set_font("Helvetica", "B", 10)
            score_txt = f" | {edu.score}" if edu.score else ""
            pdf.multi_cell(0, 5, f"{edu.degree} - {edu.institution} ({edu.duration_or_year}{score_txt})")

    # 3. Technical Skills
    pdf.section_header("Technical Skills")
    for cat in resume.categorized_skills:
        pdf.set_font("Helvetica", "B", 10)
        pdf.write(5, f"{cat.category_name}: ")
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 5, ", ".join(cat.skills))

    # 4. Projects
    if resume.projects:
        pdf.section_header("Projects")
        for proj in resume.projects:
            pdf.set_font("Helvetica", "B", 10.5)
            tech_str = " | ".join(proj.tech_stack)
            pdf.multi_cell(0, 5.5, f"{proj.title} ({tech_str})")
            pdf.set_font("Helvetica", "", 10)
            for bullet in proj.bullet_points:
                pdf.multi_cell(0, 5, f"  - {bullet}")
            pdf.ln(1.5)

    # 5. Experience
    if resume.experience:
        pdf.section_header("Experience")
        for exp in resume.experience:
            pdf.set_font("Helvetica", "B", 10.5)
            pdf.multi_cell(0, 5.5, f"{exp.role} - {exp.organization} ({exp.duration})")
            pdf.set_font("Helvetica", "", 10)
            for bullet in exp.bullet_points:
                pdf.multi_cell(0, 5, f"  - {bullet}")
            pdf.ln(1.5)

    # 6. Certifications
    if resume.certifications:
        pdf.section_header("Certifications & Simulations")
        pdf.set_font("Helvetica", "", 10)
        for cert in resume.certifications:
            pdf.multi_cell(0, 5, f"  - {cert}")

    return bytes(pdf.output())