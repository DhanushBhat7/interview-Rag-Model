from reportlab.lib.pagesizes import A4
from io import BytesIO

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

from reportlab.lib.styles import getSampleStyleSheet

from reportlab.lib.units import inch


def generate_pdf(
    company,
    job_role,
    answer):

    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()

    elements = []

    title = Paragraph(
        "AI Interview Preparation Report",
        styles["Title"]
    )

    elements.append(title)

    elements.append(
        Spacer(1, 0.3 * inch)
    )

    information = f"""

    <b>Target Company:</b> {company}<br/><br/>

    <b>Job Role:</b> {job_role}
    """

    elements.append(
        Paragraph(
            information,
            styles["Normal"]
        )
    )

    elements.append(
        Spacer(1, 0.3 * inch)
    )

    formatted_answer = answer.replace(
        "\n",
        "<br/>"
    )

    elements.append(
        Paragraph(
            formatted_answer,
            styles["BodyText"]
        )
    )

    document.build(elements)

    return buffer.getvalue()