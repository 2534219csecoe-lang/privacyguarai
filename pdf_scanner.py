
import fitz

from modules.detector import detect_pii
from assistant import build_scan_summary


def scan_and_redact_pdf(pdf_bytes):

    doc = fitz.open(
        stream=pdf_bytes,
        filetype="pdf"
    )

    all_findings = []
    notes = []

    for page_number, page in enumerate(doc, start=1):

        page_text = page.get_text("text")

        findings = detect_pii(page_text)

        for finding in findings:

            value = page_text[
                finding["start"]:finding["end"]
            ]

            if not value.strip():
                continue

            rectangles = page.search_for(value)

            if not rectangles:

                notes.append(
                    f"Page {page_number}: text mapping failed."
                )

                continue

            for rectangle in rectangles:

                page.add_redact_annot(
                    rectangle,
                    fill=(0, 0, 0)
                )

            all_findings.append(finding)

        if findings:
            page.apply_redactions()

    output = doc.tobytes(
        garbage=4,
        deflate=True
    )

    doc.close()

    summary = build_scan_summary(all_findings)

    return output, all_findings, summary, notes
