CATEGORY_MAP = {
    "PERSON": "Personal Information",
    "EMAIL_ADDRESS": "Personal Information",
    "IN_PHONE": "Personal Information",
    "GPE": "Personal Information",
    "LOC": "Personal Information",
    "DATE_OF_BIRTH": "Personal Information",

    "IN_AADHAAR": "Identity Information",
    "IN_PAN": "Identity Information",

    "BANK_ACCOUNT": "Financial Information",
    "CREDIT_CARD": "Financial Information",

    "DATE": "Other Information",

    "PASSWORD": "Digital Security",
    "API_KEY": "Digital Security",
    "SECRET_KEY": "Digital Security",
    "ACCESS_TOKEN": "Digital Security",
}


def classify_findings(findings):
    classified = []

    for finding in findings:
        item = finding.copy()

        label = item.get("label", "UNKNOWN")

        item["classification"] = CATEGORY_MAP.get(
            label,
            "Other Information"
        )

        classified.append(item)

    return classified


def get_category_summary(findings):
    summary = {}

    for finding in findings:
        category = finding.get(
            "classification",
            "Other Information"
        )

        summary[category] = summary.get(category, 0) + 1

    return summary
