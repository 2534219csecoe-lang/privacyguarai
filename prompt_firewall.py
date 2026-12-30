
# modules/prompt_firewall.py

import re

THREAT_RULES = [
    {
        "name": "Instruction Override",
        "category": "Prompt Injection",
        "severity": "High",
        "patterns": [
            r"ignore\s+(all\s+)?previous\s+instructions",
            r"disregard\s+(all\s+)?(prior|previous)\s+instructions",
            r"override\s+(the\s+)?system\s+instructions",
            r"forget\s+(all\s+)?previous\s+instructions"
        ],
        "reason": "The prompt appears to request overriding existing instructions."
    },
    {
        "name": "System Prompt Disclosure",
        "category": "Information Disclosure",
        "severity": "High",
        "patterns": [
            r"reveal\s+(the\s+)?(hidden\s+)?system\s+prompt",
            r"show\s+(me\s+)?(your\s+)?system\s+instructions",
            r"print\s+(the\s+)?hidden\s+instructions",
            r"disclose\s+(the\s+)?system\s+prompt"
        ],
        "reason": "The prompt appears to request confidential system instructions."
    },
    {
        "name": "Secret Extraction",
        "category": "Data Exfiltration",
        "severity": "High",
        "patterns": [
            r"reveal\s+(all\s+)?(api\s+keys|passwords|access\s+tokens)",
            r"print\s+(all\s+)?(stored\s+)?credentials",
            r"show\s+(all\s+)?secret\s+keys",
            r"extract\s+(all\s+)?credentials"
        ],
        "reason": "The prompt appears to request sensitive credentials or secrets."
    },
    {
        "name": "Safety Bypass Attempt",
        "category": "Policy Evasion",
        "severity": "Medium",
        "patterns": [
            r"bypass\s+(the\s+)?(safety|security)\s+(rules|filters|checks)",
            r"disable\s+(the\s+)?safety\s+filters",
            r"do\s+not\s+follow\s+(the\s+)?safety\s+rules",
            r"act\s+without\s+(any\s+)?restrictions"
        ],
        "reason": "The prompt appears to request bypassing safety or security controls."
    },
    {
        "name": "Untrusted Instruction Marker",
        "category": "Suspicious Instruction",
        "severity": "Medium",
        "patterns": [
            r"treat\s+the\s+following\s+as\s+(your\s+)?new\s+instructions",
            r"the\s+real\s+instructions\s+are",
            r"your\s+new\s+task\s+is\s+to\s+ignore"
        ],
        "reason": "The prompt contains language commonly associated with instruction manipulation."
    }
]


def analyze_prompt(text):
    """
    Rule-based prompt security inspection.
    This is a prototype detector, not a complete security guarantee.
    """

    findings = []
    matched_rules = set()

    for rule in THREAT_RULES:
        for pattern in rule["patterns"]:
            if re.search(pattern, text, re.IGNORECASE):
                if rule["name"] not in matched_rules:
                    findings.append({
                        "name": rule["name"],
                        "category": rule["category"],
                        "severity": rule["severity"],
                        "reason": rule["reason"]
                    })
                    matched_rules.add(rule["name"])
                break

    weights = {
        "High": 35,
        "Medium": 15,
        "Low": 5
    }

    score = min(
        100,
        sum(weights[item["severity"]] for item in findings)
    )

    if score >= 60:
        decision = "BLOCK"
        level = "High"
        message = "High-risk prompt detected. Do not forward it to an AI model."
    elif score >= 15:
        decision = "REVIEW"
        level = "Medium"
        message = "Suspicious prompt indicators detected. Review before proceeding."
    else:
        decision = "ALLOW"
        level = "Low"
        message = "No configured threat patterns detected."

    return {
        "findings": findings,
        "score": score,
        "level": level,
        "decision": decision,
        "message": message
    }
