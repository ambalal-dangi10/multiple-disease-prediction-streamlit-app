from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4
from datetime import datetime

def generate_pdf(username, disease, result, risk):
    file_name = f"{username}_{disease}_report.pdf"
    doc = SimpleDocTemplate(file_name, pagesize=A4)
    elements = []
    style = ParagraphStyle(name='Normal', fontSize=14)

    elements.append(Paragraph("AI Health Assistant Report", style))
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(f"Patient: {username}", style))
    elements.append(Paragraph(f"Disease: {disease}", style))
    elements.append(Paragraph(f"Result: {result}", style))
    elements.append(Paragraph(f"Risk Percentage: {risk}%", style))
    elements.append(Paragraph(f"Date: {datetime.now()}", style))

    doc.build(elements)
    return file_name