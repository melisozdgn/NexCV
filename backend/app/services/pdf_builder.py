import io, os
from fpdf import FPDF
from app.schemas import TailoredCVData

def build_cv_pdf_bytes(cv: TailoredCVData) -> bytes:
    pdf = FPDF(format="A4", unit="mm")
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.add_page()
    font_family = "Helvetica"
    for regular, bold in [(r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\arialbd.ttf"), (r"/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", r"/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")]:
        if os.path.exists(regular) and os.path.exists(bold):
            pdf.add_font("AppFont", "", regular)
            pdf.add_font("AppFont", "B", bold)
            font_family = "AppFont"
            break
    def section(title: str):
        pdf.ln(3)
        pdf.set_font(font_family, "B", 10.5)
        pdf.set_text_color(25, 45, 85)
        pdf.cell(0, 5.5, title.upper(), new_x="LMARGIN", new_y="NEXT")
        pdf.set_draw_color(180, 190, 210)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(2)
        pdf.set_text_color(25, 25, 25)
    pdf.set_font(font_family, "B", 16)
    pdf.cell(0, 7.5, cv.full_name, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(font_family, "B", 10)
    pdf.set_text_color(55, 75, 120)
    pdf.cell(0, 5, cv.headline, new_x="LMARGIN", new_y="NEXT")
    if cv.contact_line.strip():
        pdf.set_font(font_family, "", 8.8)
        pdf.set_text_color(80, 80, 80)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(0, 4.5, cv.contact_line)
    if cv.summary.strip():
        section("Summary")
        pdf.set_font(font_family, "", 9.2)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(0, 4.6, cv.summary)
    if cv.skill_groups:
        section("Skills")
        for g in cv.skill_groups:
            pdf.set_font(font_family, "B", 9)
            pdf.set_x(pdf.l_margin)
            pdf.write(4.5, g.category + ": ")
            pdf.set_font(font_family, "", 9)
            pdf.multi_cell(0, 4.5, ", ".join(g.items))
    elif cv.skills:
        section("Skills")
        pdf.set_font(font_family, "", 9)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(0, 4.5, ", ".join(cv.skills))
    if cv.experiences:
        section("Experience")
        for e in cv.experiences:
            pdf.set_font(font_family, "B", 9.5)
            pdf.set_x(pdf.l_margin)
            pdf.cell(0, 5, e.role + " | " + e.company + " (" + e.period + ")", new_x="LMARGIN", new_y="NEXT")
            pdf.set_font(font_family, "", 9)
            for h in e.highlights:
                pdf.set_x(pdf.l_margin)
                pdf.multi_cell(0, 4.5, "- " + h)
            pdf.ln(1)
    if cv.projects:
        section("Projects")
        for p in cv.projects:
            tech = (" (" + ", ".join(p.tech_stack) + ")") if p.tech_stack else ""
            pdf.set_font(font_family, "B", 9.5)
            pdf.set_x(pdf.l_margin)
            pdf.cell(0, 5, p.name + tech, new_x="LMARGIN", new_y="NEXT")
            pdf.set_font(font_family, "", 9)
            for h in p.highlights:
                pdf.set_x(pdf.l_margin)
                pdf.multi_cell(0, 4.5, "- " + h)
            pdf.ln(1)
    if cv.education:
        section("Education")
        pdf.set_font(font_family, "", 9)
        for ed in cv.education:
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(0, 4.5, "- " + ed)
    out = io.BytesIO()
    pdf.output(out)
    return out.getvalue()