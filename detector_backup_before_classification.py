import re
import spacy
from functools import lru_cache


# ==================================================
# 1. PII REGEX PATTERNS
# ==================================================

PATTERNS = {

    # Aadhaar number
    "IN_AADHAAR": re.compile(
        r"(?<!\d)\d{4}[\s-]?\d{4}[\s-]?\d{4}(?!\d)"
    ),

    # Indian PAN
    "IN_PAN": re.compile(
        r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
        re.IGNORECASE
    ),

    # Email - supports subdomains and trailing punctuation
    "EMAIL_ADDRESS": re.compile(
        r"(?<![\w.+-])"
        r"[A-Z0-9._%+-]+"
        r"@"
        r"[A-Z0-9-]+"
        r"(?:\.[A-Z0-9-]+)+"
        r"(?![\w-])",
        re.IGNORECASE
    ),

    # Indian mobile number
    "IN_PHONE": re.compile(
        r"(?<!\d)"
        r"(?:\+91[\s-]?)?"
        r"[6-9]\d{4}[\s-]?\d{5}"
        r"(?!\d)"
    ),

    # Credit card candidate
    "CREDIT_CARD": re.compile(
        r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)"
    ),

    # Date of birth with context
    "DATE_OF_BIRTH": re.compile(
        r"\b(?:DOB|D\.O\.B|Date of Birth)"
        r"\s*(?:is|:|-)?\s*"
        r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b",
        re.IGNORECASE
    ),

    # General dates
    "DATE": re.compile(
        r"\b(?:"
        r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}"
        r"|"
        r"\d{1,2}\s+"
        r"(?:January|February|March|April|May|June|"
        r"July|August|September|October|November|December)"
        r"\s+\d{4}"
        r")\b",
        re.IGNORECASE
    ),

    # Bank account with contextual keyword
    "BANK_ACCOUNT": re.compile(
        r"\b(?:account number|account no|bank account|A/C)"
        r"\s*(?:is|:|-)?\s*"
        r"(\d{9,18})\b",
        re.IGNORECASE
    )
}


# ==================================================
# 2. DETECTION PRIORITY
# ==================================================

PRIORITY = {
    "BANK_ACCOUNT": 110,
    "CREDIT_CARD": 105,
    "IN_AADHAAR": 100,
    "IN_PAN": 95,
    "EMAIL_ADDRESS": 90,
    "IN_PHONE": 85,
    "DATE_OF_BIRTH": 80,
    "PERSON": 70,
    "GPE": 65,
    "LOC": 65,
    "DATE": 50
}


# ==================================================
# 3. LOAD SPACY MODEL
# ==================================================

@lru_cache(maxsize=1)
def load_nlp():

    try:
        return spacy.load("en_core_web_sm")

    except (OSError, ImportError):
        return None


# ==================================================
# 4. ADD RESULT HELPER
# ==================================================

def make_result(label, source, text, start, end):

    return {
        "label": label,
        "category": label,
        "source": source,
        "text": text,
        "start": start,
        "end": end
    }


# ==================================================
# 5. CONTEXTUAL PERSON DETECTION
# ==================================================

def detect_contextual_person(text):

    results = []

    patterns = [
        re.compile(
            r"\bmy name is\s+"
            r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3})",
            re.IGNORECASE
        ),

        re.compile(
            r"\bname\s*:\s*"
            r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3})",
            re.IGNORECASE
        )
    ]

    for pattern in patterns:

        for match in pattern.finditer(text):

            start, end = match.span(1)

            results.append(
                make_result(
                    "PERSON",
                    "regex",
                    text[start:end],
                    start,
                    end
                )
            )

    return results


# ==================================================
# 6. SPACY NER DETECTION
# ==================================================

def detect_ner_entities(text):

    nlp = load_nlp()

    if nlp is None:
        return []

    try:
        doc = nlp(text)

    except Exception:
        return []

    results = []

    for ent in doc.ents:

        label = ent.label_

        if label not in ("PERSON", "GPE", "LOC"):
            continue

        # Avoid duplicate/conflicting location detection
        # for names explicitly introduced by "my name is".
        if label in ("GPE", "LOC"):

            preceding = text[
                max(0, ent.start_char - 20):ent.start_char
            ]

            if re.search(
                r"\bmy\s+name\s+is\s*$",
                preceding,
                re.IGNORECASE
            ):
                continue

        results.append(
            make_result(
                label,
                "spacy",
                ent.text,
                ent.start_char,
                ent.end_char
            )
        )

    return results


# ==================================================
# 7. MAIN PII DETECTION
# ==================================================

def detect_pii(text):

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    if not text.strip():
        return []

    results = []

    # ----------------------------------------------
    # Regex-based detection
    # ----------------------------------------------

    for label, pattern in PATTERNS.items():

        for match in pattern.finditer(text):

            # Bank account capture group contains
            # only the account number.
            if label == "BANK_ACCOUNT":
                start, end = match.span(1)

            else:
                start, end = match.span()

            results.append(
                make_result(
                    label,
                    "regex",
                    text[start:end],
                    start,
                    end
                )
            )

    # ----------------------------------------------
    # Context-based person detection
    # ----------------------------------------------

    results.extend(
        detect_contextual_person(text)
    )

    # ----------------------------------------------
    # Optional spaCy detection
    # ----------------------------------------------

    results.extend(
        detect_ner_entities(text)
    )

    # ----------------------------------------------
    # Prevent Aadhaar / bank account overlap
    # ----------------------------------------------

    bank_spans = [
        (item["start"], item["end"])
        for item in results
        if item["label"] == "BANK_ACCOUNT"
    ]

    filtered_results = []

    for item in results:

        if item["label"] == "IN_AADHAAR":

            overlaps_bank = any(
                item["start"] < bank_end
                and item["end"] > bank_start
                for bank_start, bank_end in bank_spans
            )

            if overlaps_bank:
                continue

        filtered_results.append(item)

    # ----------------------------------------------
    # Remove exact duplicate findings
    # ----------------------------------------------

    unique_results = {}

    for item in filtered_results:

        key = (
            item["label"],
            item["start"],
            item["end"]
        )

        unique_results[key] = item

    results = list(unique_results.values())

    # ----------------------------------------------
    # Sort findings
    # ----------------------------------------------

    results.sort(
        key=lambda item: (
            item["start"],
            -PRIORITY.get(item["label"], 0),
            -(item["end"] - item["start"])
        )
    )

    return results


# ==================================================
# 8. BACKWARD COMPATIBILITY
# ==================================================

def detect_entities(text):
    return detect_pii(text)
