
import re

try:
    import spacy
    try:
        nlp = spacy.load("en_core_web_sm")
    except OSError:
        nlp = None
except ImportError:
    nlp = None


PATTERNS = {
    "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",

    "PHONE": r"(?<!\w)(?:\+?\d{1,3}[-.\s]?)?(?:\d[-.\s]?){9,12}\b",

    "AADHAAR": r"(?<!\d)(?:\d{4}[ -]?){3}(?!\d)",

    "PAN": r"\b[A-Z]{5}\d{4}[A-Z]\b",

    "IFSC": r"\b[A-Z]{4}0[A-Z0-9]{6}\b",

    "PASSPORT": r"\b[A-Z][0-9]{7}\b",

    "IP_ADDRESS": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",

    "URL": r"https?://[^\s]+"
}


def detect_pii(text, nlp=None):

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    if not text:
        return []

    findings = []

    for label, pattern in PATTERNS.items():

        for match in re.finditer(pattern, text, re.IGNORECASE):

            findings.append({
                "start": match.start(),
                "end": match.end(),
                "label": label,
                "category": label.lower()
            })

    model = nlp if nlp is not None else globals()["nlp"]

    if model is not None:

        doc = model(text)

        for ent in doc.ents:

            if ent.label_ in [
                "PERSON",
                "ORG",
                "GPE",
                "LOC",
                "DATE"
            ]:

                findings.append({
                    "start": ent.start_char,
                    "end": ent.end_char,
                    "label": ent.label_,
                    "category": ent.label_.lower()
                })

    unique = {}

    for item in findings:

        key = (
            item["start"],
            item["end"]
        )

        unique[key] = item

    return sorted(
        unique.values(),
        key=lambda x: (x["start"], x["end"])
    )


def detect_sensitive_data(text, nlp=None):
    return detect_pii(text, nlp)


def detect_entities(text, nlp=None):
    return detect_pii(text, nlp)
