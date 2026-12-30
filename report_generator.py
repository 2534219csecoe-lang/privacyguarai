
# modules/report_generator.py
from modules.prompt_firewall import analyze_prompt
from modules.report_generator import generate_security_report
from io import BytesIO
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


def generate_security_report(result, firewall_result=None):
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=42,
        leftMargin=42,
        topMargin=42,
        bottomMargin=42
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#17365D"),
        alignment=TA_CENTER,
        fontSize=21,
        spaceAfter=8
    )

    section_style = ParagraphStyle(
        "Section",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#245A91"),
        spaceBefore=15,
        spaceAfter=8
    )

    body_style = styles["BodyText"]

    story = []

    story.append(Paragraph(
        "PRIVACYGUARD AI",
        title_style
    ))

    story.append(Paragraph(
        "Enterprise Security Analysis Report",
        ParagraphStyle(
            "Subtitle",
            parent=body_style,
            alignment=TA_CENTER
        )
    ))

    story.append(Spacer(1, 18))

    story.append(Paragraph(
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        body_style
    ))

    story.append(Paragraph(
        "Report type: Prototype security assessment",
        body_style
    ))

    story.append(Paragraph(
        "Sensitive values are intentionally excluded from this report.",
        body_style
    ))

    story.append(Paragraph(
        "1. Sensitive Information Analysis",
        section_style
    ))

    pii_findings = result.get("findings", [])

    summary_data = [
        ["Metric", "Result"],
        ["Detected fields", str(len(pii_findings))],
        ["PII risk score", str(result.get("score", 0)) + "/100"],
        ["PII risk level", str(result.get("level", "Unknown"))]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[230, 230]
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D6DFEA")),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F2F6FA"))
    ]))

    story.append(summary_table)
    story.append(Spacer(1, 12))

    story.append(Paragraph(
        "Detected Categories",
        section_style
    ))

    if pii_findings:
        category_data = [["Detected Field", "Category", "Status"]]

        for item in pii_findings:
            category_data.append([
                str(item.get("label", "Unknown")),
                str(item.get("category", "Unknown")),
                "Masked"
            ])

        category_table = Table(
            category_data,
            colWidths=[150, 170, 140]
        )

        category_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#245A91")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D6DFEA")),
            ("PADDING", (0, 0), (-1, -1), 7),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F2F6FA"))
        ]))

        story.append(category_table)
    else:
        story.append(Paragraph(
            "No configured sensitive fields were detected.",
            body_style
        ))

    if firewall_result:
        story.append(Paragraph(
            "2. Prompt Firewall Analysis",
            section_style
        ))

        firewall_data = [
            ["Metric", "Result"],
            ["Firewall decision", firewall_result.get("decision", "Unknown")],
            ["Threat score", str(firewall_result.get("score", 0)) + "/100"],
            ["Threat level", firewall_result.get("level", "Unknown")]
        ]

        firewall_table = Table(
            firewall_data,
            colWidths=[230, 230]
        )

        firewall_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D6DFEA")),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F2F6FA"))
        ]))

        story.append(firewall_table)

        story.append(Paragraph(
            "Threat Indicators",
            section_style
        ))

        threat_findings = firewall_result.get("findings", [])

        if threat_findings:
            threat_data = [["Threat", "Category", "Severity"]]

            for item in threat_findings:
                threat_data.append([
                    item["name"],
                    item["category"],
                    item["severity"]
                ])

            threat_table = Table(
                threat_data,
                colWidths=[155, 150, 155]
            )

            threat_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#245A91")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D6DFEA")),
                ("PADDING", (0, 0), (-1, -1), 7)
            ]))

            story.append(threat_table)
        else:
            story.append(Paragraph(
                "No configured prompt threat patterns were detected.",
                body_style
            ))

        story.append(Paragraph(
            firewall_result.get("message", ""),
            body_style
        ))

    story.append(Spacer(1, 20))

    story.append(Paragraph(
        "Disclaimer",
        section_style
    ))

    story.append(Paragraph(
        "This report is generated by a demonstration prototype. "
        "Detection is based on configured rules and patterns. "
        "A clean result does not guarantee that content is safe. "
        "Do not use this prototype as the sole security control "
        "for production systems.",
        body_style
    ))

    doc.build(story)

    buffer.seek(0)
    return buffer.getvalue()
