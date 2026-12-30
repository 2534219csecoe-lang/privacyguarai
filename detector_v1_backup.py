
import re


def detect_persons(text, nlp=None):
    if not isinstance(text, str):
        return []

    results = []

    # Context-based name detection
    pattern = re.compile(
        r"\bmy\s+name\s+is\s+([A-Za-z][A-Za-z'-]*)\b",
        re.IGNORECASE
    )

    for match in pattern.finditer(text):
        start, end = match.span(1)

        results.append({
            "start": start,
            "end": end,
            "label": "PERSON"
        })

    # Optional spaCy NER detection
    if nlp is not None:
        doc = nlp(text)

        for ent in doc.ents:
            if ent.label_ == "PERSON":
                item = {
                    "start": ent.start_char,
                    "end": ent.end_char,
                    "label": "PERSON"
                }

                if item not in results:
                    results.append(item)

    return results


def detect_pii(text):
    if not isinstance(text, str):
        return []

    results = []

    patterns = {
        "EMAIL_ADDRESS": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        "IN_PAN": r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
        "IN_PHONE": r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)"
    }

    # Detect email, PAN and phone
    for label, pattern in patterns.items():
        for match in re.finditer(pattern, text):
            results.append({
                "start": match.start(),
                "end": match.end(),
                "label": label
            })

    # Aadhaar detection requires Aadhaar-related context
    aadhaar_pattern = re.compile(
        r"\b(?:aadhaar|aadhar)\s*(?:number|no\.?)?\s*(?:is|:)?\s*"
        r"(\d{4}[ -]?\d{4}[ -]?\d{4})\b",
        re.IGNORECASE
    )

    for match in aadhaar_pattern.finditer(text):
        start, end = match.span(1)

        results.append({
            "start": start,
            "end": end,
            "label": "IN_AADHAAR"
        })

    # Detect person names
    results.extend(detect_persons(text))

    # Remove exact duplicates
    unique_results = []
    seen = set()

    for item in results:
        key = (item["start"], item["end"], item["label"])

        if key not in seen:
            seen.add(key)
            unique_results.append(item)

    return sorted(
        unique_results,
        key=lambda item: (item["start"], item["end"])
    )
