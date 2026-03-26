from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas


def _draw_wrapped_text(pdf: canvas.Canvas, text: str, x: int, y: int, width: int, font_size: int = 10) -> int:
    lines = simpleSplit(text, "Helvetica", font_size, width)
    for line in lines:
        pdf.drawString(x, y, line)
        y -= 14
    return y


def generate_plan_pdf(asset_name: str, owner: str, rto_hours: float, rpo_hours: float, steps: list[dict]) -> bytes:
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    y = height - 50
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(40, y, "Business Continuity Recovery Plan")

    y -= 30
    pdf.setFont("Helvetica", 11)
    pdf.drawString(40, y, f"Asset: {asset_name}")
    y -= 18
    pdf.drawString(40, y, f"Owner: {owner}")
    y -= 18
    pdf.drawString(40, y, f"RTO (hours): {rto_hours}")
    y -= 18
    pdf.drawString(40, y, f"RPO (hours): {rpo_hours}")

    y -= 26
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(40, y, "Recovery Steps")
    y -= 18

    pdf.setFont("Helvetica", 10)
    for index, step in enumerate(steps, start=1):
        title = step.get("title", f"Step {index}")
        details = step.get("details", "No details")
        y = _draw_wrapped_text(pdf, f"{index}. {title}", 40, y, 520)
        y = _draw_wrapped_text(pdf, f"   - {details}", 40, y, 520)
        y -= 6
        if y < 80:
            pdf.showPage()
            y = height - 50
            pdf.setFont("Helvetica", 10)

    pdf.showPage()
    pdf.save()

    buffer.seek(0)
    return buffer.getvalue()
