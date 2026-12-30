
# --------------------------------------------------
# PRIVACYGUARD AI - RISK SCORING MODULE
# --------------------------------------------------


# --------------------------------------------------
# RISK WEIGHTS
# --------------------------------------------------

WEIGHTS = {

    # Personal Information
    "PERSON": 15,
    "EMAIL_ADDRESS": 15,
    "EMAIL": 15,
    "IN_PHONE": 20,
    "PHONE": 20,
    "LOCATION": 15,
    "LOC": 15,
    "GPE": 15,
    "ADDRESS": 20,
    "DATE_OF_BIRTH": 20,
    "DOB": 20,
    "DATE": 5,

    # Identity Information
    "IN_AADHAAR": 35,
    "AADHAAR": 35,
    "IN_PAN": 30,
    "PAN": 30,
    "PASSPORT": 30,
    "NATIONAL_ID": 35,

    # Authentication Information
    "USERNAME": 15,
    "PASSWORD": 40,

    # Financial Information
    "BANK_NAME": 10,
    "BANK_ACCOUNT": 35,
    "ACCOUNT_NUMBER": 35,
    "ROUTING_NUMBER": 25,
    "IFSC": 20,
    "CREDIT_CARD": 40,
    "CVV": 40,

    # Technical Secrets
    "API_KEY": 40,
    "SECRET_KEY": 40,
    "ACCESS_TOKEN": 40,
    "REFRESH_TOKEN": 40,
    "DATABASE_PASSWORD": 40,

    # Identifiers
    "EMPLOYEE_ID": 15,
    "STAFF_ID": 15,

    # Medical Information
    "MEDICAL_RECORD_ID": 25,
    "PATIENT_ID": 25,

    # Other
    "ORGANIZATION": 10,
}

RISK_WEIGHTS = WEIGHTS

DEFAULT_WEIGHT = 10


# --------------------------------------------------
# CATEGORY MAPPING
# --------------------------------------------------

CATEGORY_MAP = {

    "Personal Information": [
        "PERSON",
        "EMAIL_ADDRESS",
        "EMAIL",
        "IN_PHONE",
        "PHONE",
        "LOCATION",
        "LOC",
        "GPE",
        "ADDRESS",
        "DATE_OF_BIRTH",
        "DOB",
        "DATE",
    ],

    "Identity Information": [
        "IN_AADHAAR",
        "AADHAAR",
        "IN_PAN",
        "PAN",
        "PASSPORT",
        "NATIONAL_ID",
    ],

    "Authentication": [
        "USERNAME",
        "PASSWORD",
    ],

    "Financial Information": [
        "BANK_NAME",
        "BANK_ACCOUNT",
        "ACCOUNT_NUMBER",
        "ROUTING_NUMBER",
        "IFSC",
        "CREDIT_CARD",
        "CVV",
    ],

    "Technical Secrets": [
        "API_KEY",
        "SECRET_KEY",
        "ACCESS_TOKEN",
        "REFRESH_TOKEN",
        "DATABASE_PASSWORD",
    ],

    "Identifiers": [
        "EMPLOYEE_ID",
        "STAFF_ID",
    ],

    "Medical Information": [
        "MEDICAL_RECORD_ID",
        "PATIENT_ID",
    ],

    "Other Information": [
        "ORGANIZATION",
    ],
}


# --------------------------------------------------
# GET RISK LEVEL
# --------------------------------------------------

def get_risk_level(score):

    if isinstance(score, dict):
        score = score.get("score", 0)

    try:
        score = float(score)
    except (TypeError, ValueError):
        score = 0

    if score >= 70:
        return "High"

    elif score >= 30:
        return "Medium"

    return "Low"


# --------------------------------------------------
# GET CATEGORY
# --------------------------------------------------

def get_category(label):

    label = str(label).strip().upper()

    for category, labels in CATEGORY_MAP.items():

        if label in labels:
            return category

    return "Other Information"


# --------------------------------------------------
# CATEGORY SUMMARY
# --------------------------------------------------

def get_category_summary(findings):

    summary = {}

    if not isinstance(findings, (list, tuple)):
        return summary

    for finding in findings:

        if not isinstance(finding, dict):
            continue

        label = finding.get("label", "")

        if not label:
            continue

        category = get_category(label)

        summary[category] = (
            summary.get(category, 0) + 1
        )

    return summary


# --------------------------------------------------
# CALCULATE RISK
# --------------------------------------------------

def calculate_risk(findings):

    if not isinstance(findings, (list, tuple)):
        findings = []

    score = 0

    seen_spans = set()

    detected_categories = []

    detected_labels = []

    for finding in findings:

        if not isinstance(finding, dict):
            continue

        label = finding.get("label", "")

        if not isinstance(label, str):
            continue

        label = label.strip().upper()

        if not label:
            continue

        start = finding.get("start")
        end = finding.get("end")

        # Avoid duplicate detections of the same span.
        if type(start) is int and type(end) is int:

            span = (start, end)

            if span in seen_spans:
                continue

            seen_spans.add(span)

        weight = WEIGHTS.get(
            label,
            DEFAULT_WEIGHT
        )

        score += weight

        category = get_category(label)

        if category not in detected_categories:
            detected_categories.append(category)

        if label not in detected_labels:
            detected_labels.append(label)

    # Maximum score is 100.
    score = min(score, 100)

    level = get_risk_level(score)

    # Risk messages.
    if level == "High":

        message = (
            "High privacy risk detected. "
            "Review sensitive information before sharing."
        )

    elif level == "Medium":

        message = (
            "Moderate privacy risk detected. "
            "Some sensitive information was identified."
        )

    else:

        message = (
            "Low privacy risk detected. "
            "Few or no sensitive findings were identified."
        )

    return {

        "score": score,

        "level": level,

        "message": message,

        "categories": detected_categories,

        "labels": detected_labels,

        "category_summary": get_category_summary(findings),

        "total_findings": len(seen_spans) if findings else 0

    }


# --------------------------------------------------
# COMPATIBILITY FUNCTION
# --------------------------------------------------

def calculate_risk_score(findings):

    return calculate_risk(findings)
