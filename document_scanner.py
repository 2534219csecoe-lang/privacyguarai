
import io
from pypdf import PdfReader
from docx import Document

from modules.detector import detect_pii
from modules.masker import mask_text
from modules.document_scanner import scan_document

def extract_pdf_text(file_bytes):
    """Extract text from a PDF file."""

    try:
        reader = PdfReader(io.BytesIO(file_bytes))

        pages = []

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""

            if text.strip():
                pages.append(
                    f"\n--- Page {page_number} ---\n{text}"
                )

        return "\n".join(pages)

    except Exception as error:
        raise ValueError(
            f"Unable to read PDF: {error}"
        )


def extract_docx_text(file_bytes):
    """Extract paragraphs and table text from DOCX."""

    try:
        document = Document(io.BytesIO(file_bytes))

        content = []

        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                content.append(paragraph.text)

        for table in document.tables:
            for row in table.rows:
                row_text = " | ".join(
                    cell.text.strip() for cell in row.cells
                )

                if row_text.strip():
                    content.append(row_text)

        return "\n".join(content)

    except Exception as error:
        raise ValueError(
            f"Unable to read DOCX: {error}"
        )


def scan_document(uploaded_file):
    """Extract and scan an uploaded PDF or DOCX."""

    file_name = uploaded_file.name.lower()
    file_bytes = uploaded_file.getvalue()

    if file_name.endswith(".pdf"):
        extracted_text = extract_pdf_text(file_bytes)

    elif file_name.endswith(".docx"):
        extracted_text = extract_docx_text(file_bytes)

    else:
        raise ValueError(
            "Unsupported file. Please upload PDF or DOCX."
        )

    if not extracted_text.strip():
        raise ValueError(
            "No readable text found in this document."
        )

    findings = detect_pii(extracted_text)
    masked_text = mask_text(extracted_text)

    return {
        "file_name": uploaded_file.name,
        "extracted_text": extracted_text,
        "findings": findings,
        "total_findings": len(findings),
        "masked_text": masked_text,
    }
