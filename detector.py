
import re
from functools import lru_cache


# ==========================================
# DETECTION PATTERNS
# ==========================================

PATTERNS = {
    "EMAIL_ADDRESS": (
        r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"
    ),

    "IN_PHONE": (
        r"(?<!\w)(?:\+?\d{1,3}[-.\s]?)?"
        r"(?:\(?\d{3}\)?[-.\s]?)\d{3}[-.\s]?\d{4}(?!\w)"
    ),

    "DATE_OF_BIRTH": (
        r"\b(?:DOB|Date of Birth|Birth Date)"
        r"\s*[:=-]\s*(?P<value>\d{1,2}[/-]\d{1,2}[/-]\d{4})"
    ),

    "DATE": r"\b\d{1,2}[/-]\d{1,2}[/-]\d{4}\b",

    "PERSON": (
        r"\b(?:Full Name|Employee Name|Name|my name is|name is|full name is)"
        r"\s*[:=-]?\s*"
        r"(?P<value>[A-Z][a-z]+(?:[ \t]+[A-Z][a-z]+){1,3})"
    ),

    "LOCATION": (
        r"\b(?:Home Address|Residential Address|Street Address|Address)"
        r"\s*[:=-]\s*(?P<value>[^;\n]+)"
    ),

    "USERNAME": (
        r"\b(?:Username|User Name|Login ID)\s*[:=-]\s*"
        r"(?P<value>[^\s,;]+)"
    ),

    "PASSWORD": (
        r"\b(?:Password|Backup Password|Database Password|DB Password)"
        r"\s*[:=-]\s*(?P<value>[^\s,;]+)"
    ),

    "BANK_ACCOUNT": (
        r"\b(?:Bank Account Number|Account Number|A/C Number)"
        r"\s*[:=-]\s*(?P<value>\d[\d\s-]{5,22}\d)"
    ),

    "IFSC": (
        r"\bIFSC(?: Code)?\s*[:=-]\s*"
        r"(?P<value>[A-Z]{4}0[A-Z0-9]{6})\b"
    ),

    "ROUTING_NUMBER": (
        r"\b(?:Routing Number|Routing No)\s*[:=-]\s*"
        r"(?P<value>\d{9})\b"
    ),

    "CREDIT_CARD": (
        r"\b(?:Credit Card Number|Card Number)\s*[:=-]?\s*"
        r"(?P<value>\d(?:[ -]?\d){12,18})\b"
    ),

    "CVV": (
        r"\b(?:CVV|CVC|Security Code)\s*[:=-]\s*"
        r"(?P<value>\d{3,4})\b"
    ),

    "BANK_NAME": (
        r"\bBank Name\s*[:=-]\s*"
        r"(?P<value>[A-Za-z][A-Za-z &.-]{1,50})"
    ),

    "API_KEY": (
        r"\b(?:API Key|API Token)\s*[:=-]\s*"
        r"(?P<value>[A-Za-z0-9_\-./+=]{6,})"
    ),

    "SECRET_KEY": (
        r"\b(?:Secret Key|Client Secret)\s*[:=-]\s*"
        r"(?P<value>[A-Za-z0-9_\-./+=]{6,})"
    ),

    "ACCESS_TOKEN": (
        r"\b(?:Access Token|Refresh Token|Bearer Token)\s*[:=-]\s*"
        r"(?P<value>[A-Za-z0-9_\-./+=]{6,})"
    ),

    "EMPLOYEE_ID": (
        r"\b(?:Employee ID|Staff ID)\s*[:=-]\s*"
        r"(?P<value>[A-Z0-9-]{4,})"
    ),

    "MEDICAL_RECORD_ID": (
        r"\b(?:Medical Record ID|Patient ID|Record ID)\s*[:=-]\s*"
        r"(?P<value>[A-Z0-9-]{4,})"
    ),

    "PASSPORT": (
        r"\b(?:Passport Number|Passport No)\s*[:=-]\s*"
        r"(?P<value>[A-Z0-9]{6,12})\b"
    ),

    "NATIONAL_ID": (
        r"\b(?:National ID|SSN|Social Security Number)\s*[:=-]\s*"
        r"(?P<value>[0-9-]{5,15})\b"
    ),

    "IN_AADHAAR": r"\b\d{4}\s\d{4}\s\d{4}\b",

    "IN_PAN": r"\b[A-Z]{5}\d{4}[A-Z]\b",
}


# Compile patterns once
_COMPILED_PATTERNS = {
    label: re.compile(pattern, re.IGNORECASE)
    for label, pattern in PATTERNS.items()
}


# ==========================================
# OPTIONAL SPACY DETECTION
# ==========================================

@lru_cache(maxsize=1)
def _load_spacy_model():
    try:
        import spacy
        return spacy.load("en_core_web_sm")
    except (ImportError, OSError):
        return None


def detect_named_entities(text):

    results = []

    nlp = _load_spacy_model()

    if nlp is None:
        return results

    try:
        doc = nlp(text)

        for ent in doc.ents:

            if ent.label_ == "PERSON":
                label = "PERSON"

            elif ent.label_ in ("GPE", "LOC"):
                label = "LOCATION"

            elif ent.label_ == "ORG":
                label = "ORGANIZATION"

            else:
                continue

            results.append({
                "label": label,
                "category": label,
                "source": "Named Entity Recognition",
                "text": ent.text,
                "start": ent.start_char,
                "end": ent.end_char
            })

    except Exception:
        return []

    return results


# ==========================================
# MAIN DETECTOR
# ==========================================

def detect_pii(text):

    if not isinstance(text, str) or not text.strip():
        return []

    findings = []

    # Regex detection
    for label, pattern in _COMPILED_PATTERNS.items():

        try:
            for match in pattern.finditer(text):

                if "value" in match.groupdict():
                    start, end = match.span("value")
                    value = match.group("value")
                else:
                    start, end = match.span()
                    value = match.group(0)

                if not value or start < 0 or end <= start:
                    continue

                findings.append({
                    "label": label,
                    "category": label,
                    "source": "Pattern Detection",
                    "text": value,
                    "start": start,
                    "end": end
                })

        except (re.error, IndexError):
            continue

    # Optional NER
    findings.extend(detect_named_entities(text))

    # Remove exact duplicate spans
    generic_labels = {"DATE", "IN_PHONE"}
    by_span = {}

    for item in findings:

        span = (item["start"], item["end"])
        current = by_span.get(span)

        if current is None:
            by_span[span] = item

        elif (
            current["label"] in generic_labels
            and item["label"] not in generic_labels
        ):
            by_span[span] = item

        elif (
            current["label"] not in generic_labels
            and item["label"] not in generic_labels
            and item["source"] == "Pattern Detection"
        ):
            by_span[span] = item

    findings = list(by_span.values())

    findings.sort(
        key=lambda item: (
            item["start"],
            -(item["end"] - item["start"])
        )
    )

    return findings
