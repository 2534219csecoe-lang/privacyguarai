
import os
import re
import time
import sqlite3
import secrets
import string
import hmac
from datetime import datetime
import hashlib

import streamlit as st
import pandas as pd
from google import genai
from google.genai import types


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="PrivacyGuard AI",
    page_icon="🛡️",
    layout="wide"
)

DB_NAME = "privacyguard_users.db"


# =====================================================
# 2. SESSION STATE
# =====================================================

DEFAULTS = {
    "logged_in_user": None,
    "history": [],
    "last_result": None,
    "document_result": None,
    "dlp_result": None,
    "core_engine_result": None,
    "secure_chat_messages": [],
    "secure_chat_pending": None,
    "custom_privacy_rules": [],
    "generated_password": ""
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = (
            value.copy() if isinstance(value, list) else value
        )


# =====================================================
# 3. DATABASE INITIALIZATION
# =====================================================

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_auth_db():

    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            salt TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# =====================================================
# 4. PASSWORD SECURITY
# =====================================================

def hash_password(password, salt):

    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        310000
    ).hex()


def generate_password(length=18):

    characters = (
        string.ascii_letters
        + string.digits
        + "!@#$%^&*()-_=+"
    )

    if length < 12:
        length = 12

    while True:

        password = "".join(
            secrets.choice(characters)
            for _ in range(length)
        )

        if (
            any(c.islower() for c in password)
            and any(c.isupper() for c in password)
            and any(c.isdigit() for c in password)
            and any(c in "!@#$%^&*()-_=+" for c in password)
        ):
            return password


# =====================================================
# 5. USER REGISTRATION
# =====================================================

def register_user(name, email, password):

    name = name.strip()
    email = email.strip().lower()

    if not name:
        return False, "Enter your name."

    if len(name) > 100:
        return False, "Name is too long."

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email
    ):
        return False, "Enter a valid email address."

    if len(password) < 12:
        return False, "Password must contain at least 12 characters."

    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    try:

        conn = get_db_connection()

        conn.execute(
            """
            INSERT INTO users
            (name, email, salt, password_hash, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                name,
                email,
                salt,
                password_hash,
                datetime.now().isoformat()
            )
        )

        conn.commit()
        conn.close()

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:

        return False, "This email is already registered."

    except sqlite3.Error:

        return False, "Database error. Please try again."


# =====================================================
# 6. USER LOGIN
# =====================================================

def login_user(email, password):

    try:

        conn = get_db_connection()

        user = conn.execute(
            """
            SELECT id, name, salt, password_hash
            FROM users
            WHERE email = ?
            """,
            (email.strip().lower(),)
        ).fetchone()

        conn.close()

        if not user:
            return False, None

        user_id, name, salt, stored_hash = user

        entered_hash = hash_password(password, salt)

        if hmac.compare_digest(entered_hash, stored_hash):

            return True, {
                "id": user_id,
                "name": name,
                "email": email.strip().lower()
            }

        return False, None

    except sqlite3.Error:

        return False, None


init_auth_db()


# =====================================================
# 7. LOGIN AND REGISTRATION SCREEN
# =====================================================

if st.session_state.logged_in_user is None:

    st.title("🛡️ PrivacyGuard AI")

    st.subheader("Welcome to PrivacyGuard AI")

    st.write(
        "Create an account or log in to access your privacy dashboard."
    )

    login_tab, register_tab = st.tabs([
        "🔐 Login",
        "📝 Register"
    ])

    with login_tab:

        st.markdown("### User Login")

        login_email = st.text_input(
            "Email Address",
            key="login_email"
        )

        login_password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login", use_container_width=True):

            if not login_email or not login_password:

                st.warning("Please enter email and password.")

            else:

                success, user = login_user(
                    login_email,
                    login_password
                )

                if success:

                    st.session_state.logged_in_user = user

                    st.success("Login successful!")

                    st.rerun()

                else:

                    st.error("Invalid email or password.")

    with register_tab:

        st.markdown("### Create New Account")

        register_name = st.text_input(
            "Full Name",
            key="register_name"
        )

        register_email = st.text_input(
            "Email Address",
            key="register_email"
        )

        register_password = st.text_input(
            "Create Password",
            type="password",
            key="register_password"
        )

        st.caption(
            "Use at least 12 characters for your password."
        )

        if st.button(
            "Generate Strong Password",
            use_container_width=True
        ):

            st.session_state.generated_password = generate_password()

        if st.session_state.generated_password:

            st.code(st.session_state.generated_password)

            if st.button("Copy password to clipboard"):
                st.code(st.session_state.generated_password)
                st.info(
                    "Select and copy the password shown above."
                )

        if st.button(
            "Create Account",
            use_container_width=True
        ):

            success, message = register_user(
                register_name,
                register_email,
                register_password
            )

            if success:

                st.success(message)
                st.info("Now open the Login tab.")

                st.session_state.generated_password = ""

            else:

                st.error(message)

    st.stop()


# =====================================================
# 8. CUSTOM CSS
# =====================================================

st.markdown("""
<style>

.stApp {
    background-color: #0b1120;
    color: #e5e7eb;
}

[data-testid="stSidebar"] {
    background-color: #111827;
    border-right: 1px solid #263244;
}

h1, h2, h3 {
    color: #f8fafc !important;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #60a5fa;
}

.subtitle {
    color: #9ca3af;
    margin-bottom: 25px;
}

div.stButton > button {
    border-radius: 8px;
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 9. HEADER
# =====================================================

st.markdown(
    '<div class="main-title">🛡️ PrivacyGuard AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Intelligent Privacy Protection Platform'
    '</div>',
    unsafe_allow_html=True
)


# =====================================================
# 10. SENSITIVE DATA DETECTION RULES
# =====================================================

LABELS = {

    "Name": [
        r"(?im)^\s*(?:full\s+name|candidate\s+name|name)"
        r"\s*[:=]\s*(?P<value>[A-Z][A-Za-z]+"
        r"(?:[ '-][A-Z][A-Za-z]+){0,3})\s*$"
    ],

    "Email": [
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ],

    "Phone": [
        r"(?<!\d)(?:\+91[-\s]?)?[6-9]\d{9}(?!\d)",
        r"(?<!\d)\d{3}[-.\s]\d{3}[-.\s]\d{4}(?!\d)"
    ],

    "Aadhaar": [
        r"(?<!\d)\d{4}[\s-]?\d{4}[\s-]?\d{4}(?!\d)"
    ],

    "Credit Card": [
        r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"
    ],

    "IP Address": [
        r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}"
        r"(?:25[0-5]|2[0-4]\d|1?\d?\d)\b"
    ],

    "Password": [
        r"(?i)\b(?:password|passwd|pwd)\s*[:=]\s*\S+"
    ],

    "API Key": [
        r"(?i)\b(?:api[_-]?key|secret[_-]?key|access[_-]?token)"
        r"\s*[:=]\s*[A-Za-z0-9_\-]{8,}\b"
    ],

    "Location": [
        r"(?im)^\s*(?:current\s+location|location|city)"
        r"\s*[:=]\s*(?P<value>[^\r\n]{2,100})",

        r"(?i)\b(?:i live in|i am from|based in|"
        r"currently living in|residing in)\s+"
        r"(?P<value>[A-Z][A-Za-z]+"
        r"(?:[ ,]+[A-Z][A-Za-z]+){0,3})"
        r"(?=[.,!?;\n]|$)"
    ],

    "Address": [
        r"(?im)^\s*(?:residential address|home address|address)"
        r"\s*[:=]\s*(?P<value>[^\r\n]{3,150})"
    ],

    "Date of Birth": [
        r"(?im)^\s*(?:date of birth|dob|birth date)"
        r"\s*[:=]\s*(?P<value>[^\r\n]{2,40})"
    ],

    "PERSON": [
        r"\b(?:my name is|name is|full name is)\s+"
        r"(?P<value>[A-Z][a-z]+"
        r"(?:\s+[A-Z][a-z]+){1,3})"
    ]
}


# =====================================================
# 11. CLASSIFICATION AND RISK
# =====================================================

CATEGORY_CLASSIFICATION = {

    "Name": "Confidential",
    "PERSON": "Confidential",
    "Email": "Confidential",
    "Phone": "Confidential",
    "Aadhaar": "Restricted",
    "Credit Card": "Restricted",
    "IP Address": "Internal",
    "Password": "Restricted",
    "API Key": "Restricted",
    "Location": "Confidential",
    "Address": "Restricted",
    "Date of Birth": "Confidential"
}

MATCH_CONFIDENCE = {

    "Name": 0.85,
    "PERSON": 0.75,
    "Email": 0.99,
    "Phone": 0.90,
    "Aadhaar": 0.95,
    "Credit Card": 0.85,
    "IP Address": 0.98,
    "Password": 0.90,
    "API Key": 0.90,
    "Location": 0.85,
    "Address": 0.90,
    "Date of Birth": 0.90
}

RISK_WEIGHTS = {

    "Name": 8,
    "PERSON": 8,
    "Email": 10,
    "Phone": 10,
    "Aadhaar": 20,
    "Credit Card": 25,
    "IP Address": 5,
    "Password": 25,
    "API Key": 25,
    "Location": 8,
    "Address": 15,
    "Date of Birth": 12
}


# =====================================================
# 12. DETECTION FUNCTION
# =====================================================

def detect_sensitive(text):

    findings = []

    if not isinstance(text, str) or not text:
        return findings

    for category, patterns in LABELS.items():

        for pattern in patterns:

            try:

                for match in re.finditer(pattern, text):

                    if "value" in match.groupdict():

                        value = match.group("value")
                        start, end = match.span("value")

                    else:

                        value = match.group()
                        start, end = match.span()

                    findings.append({
                        "category": (
                            "Name" if category == "PERSON"
                            else category
                        ),
                        "start": start,
                        "end": end,
                        "value": value,
                        "source": "Built-in Rule"
                    })

            except re.error:
                continue

    findings.sort(
        key=lambda x: (
            x["start"],
            -(x["end"] - x["start"])
        )
    )

    filtered = []
    last_end = -1

    for item in findings:

        if item["start"] >= last_end:

            filtered.append(item)
            last_end = item["end"]

    return filtered


# =====================================================
# 13. CUSTOM DETECTION
# =====================================================

def detect_custom_rules(text):

    findings = []

    for rule in st.session_state.custom_privacy_rules:

        try:

            for match in re.finditer(
                rule["pattern"],
                text
            ):

                findings.append({
                    "category": rule["name"],
                    "start": match.start(),
                    "end": match.end(),
                    "value": match.group(),
                    "source": "Custom Rule"
                })

        except re.error:
            continue

    return findings


# =====================================================
# 14. COMBINE FINDINGS
# =====================================================

def combine_findings(first, second):

    all_findings = first + second

    all_findings.sort(
        key=lambda x: (
            x["start"],
            -(x["end"] - x["start"])
        )
    )

    filtered = []
    last_end = -1

    for item in all_findings:

        if item["start"] >= last_end:

            filtered.append(item)
            last_end = item["end"]

    return filtered


# =====================================================
# 15. MASKING FUNCTION
# =====================================================

def mask_sensitive(text, findings):

    if not findings:
        return text

    spans = []

    for item in findings:

        start = item["start"]
        end = item["end"]

        if 0 <= start < end <= len(text):
            spans.append((start, end))

    spans.sort()

    filtered = []
    last_end = -1

    for start, end in spans:

        if start >= last_end:

            filtered.append((start, end))
            last_end = end

    masked = text

    for start, end in reversed(filtered):

        masked = (
            masked[:start]
            + "[REDACTED]"
            + masked[end:]
        )

    return masked


# =====================================================
# 16. RISK SCORE
# =====================================================

def calculate_risk(findings):

    score = sum(
        RISK_WEIGHTS.get(item["category"], 5)
        for item in findings
    )

    score = min(score, 100)

    if score >= 70:
        level = "Critical"

    elif score >= 40:
        level = "High"

    elif score >= 20:
        level = "Medium"

    else:
        level = "Low"

    return {
        "score": score,
        "level": level
    }


# =====================================================
# 17. CLASSIFICATION
# =====================================================

def classify_findings(findings):

    result = []

    for item in findings:

        new_item = item.copy()

        new_item["classification"] = (
            CATEGORY_CLASSIFICATION.get(
                item["category"],
                "Internal"
            )
        )

        new_item["confidence"] = MATCH_CONFIDENCE.get(
            item["category"],
            0.70
        )

        result.append(new_item)

    return result


# =====================================================
# 18. RECOMMENDATIONS
# =====================================================

def privacy_recommendations(findings):

    recommendations = []

    categories = {
        item["category"] for item in findings
    }

    recommendation_map = {

        "Name": "Mask personal names when sharing publicly.",
        "Email": "Avoid exposing personal email addresses.",
        "Phone": "Protect personal phone numbers.",
        "Aadhaar": "Never publicly share Aadhaar-like numbers.",
        "Credit Card": "Protect payment-card information.",
        "IP Address": "Review whether IP addresses need to be shared.",
        "Password": "Remove exposed passwords and change affected credentials.",
        "API Key": "Revoke exposed API keys and create replacements.",
        "Location": "Mask personal location information.",
        "Address": "Protect residential addresses.",
        "Date of Birth": "Avoid sharing date of birth publicly."
    }

    for category in categories:

        if category in recommendation_map:

            recommendations.append(
                recommendation_map[category]
            )

    if not recommendations:

        recommendations.append(
            "No supported sensitive patterns were detected."
        )

    recommendations.append(
        "Review documents manually before external sharing."
    )

    return recommendations


# =====================================================
# 19. SAVE SCAN HISTORY
# =====================================================

def save_history(scan_type, findings, risk):

    st.session_state.history.append({

        "Time": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),

        "Scan Type": scan_type,

        "Findings": len(findings),

        "Risk Score": risk["score"],

        "Risk Level": risk["level"]
    })


# =====================================================
# 20. DOCUMENT EXTRACTION
# =====================================================

def extract_text(uploaded_file):

    filename = uploaded_file.name.lower()

    try:

        if filename.endswith(".txt"):

            return uploaded_file.getvalue().decode(
                "utf-8",
                errors="ignore"
            )

        if filename.endswith(".pdf"):

            from pypdf import PdfReader

            reader = PdfReader(uploaded_file)

            return "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        if filename.endswith(".docx"):

            from docx import Document

            doc = Document(uploaded_file)

            return "\n".join(
                paragraph.text
                for paragraph in doc.paragraphs
            )

    except Exception as error:

        st.error(
            f"Document reading error: {type(error).__name__}"
        )

    return None


# =====================================================
# 21. GEMINI CONFIGURATION
# =====================================================

def get_gemini_settings():

    api_key = os.getenv("GEMINI_API_KEY", "")

    model_name = os.getenv(
        "GEMINI_MODEL",
        "gemini-2.5-flash"
    )

    try:

        if not api_key:

            api_key = st.secrets.get(
                "GEMINI_API_KEY",
                ""
            )

        model_name = st.secrets.get(
            "GEMINI_MODEL",
            model_name
        )

    except Exception:
        pass

    return api_key, model_name


SYSTEM_INSTRUCTION = """
You are PrivacyGuard AI.

Analyze user messages for privacy risks.

For resume analysis:

1. Identify sensitive information.
2. Explain privacy risks.
3. Recommend information that should be masked.
4. Generate a complete privacy-safe resume.
5. Preserve professional skills and education.

Never reconstruct information replaced with [REDACTED].

Never guess hidden names, emails, phone numbers or locations.

Use placeholders for personal information.

Do not unnecessarily remove professional information.

Do not claim that a document is completely safe.
"""


def generate_gemini_response(
    client,
    model_name,
    conversation
):

    for attempt in range(3):

        try:

            return client.models.generate_content(

                model=model_name,

                contents=conversation,

                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION
                )
            )

        except Exception as error:

            message = str(error).upper()

            temporary = (
                "503" in message
                or "UNAVAILABLE" in message
                or "429" in message
                or "RESOURCE_EXHAUSTED" in message
            )

            if temporary and attempt < 2:

                time.sleep(2 ** (attempt + 1))

            else:

                raise


# =====================================================
# 22. SIDEBAR NAVIGATION
# =====================================================

st.sidebar.title("🛡️ PrivacyGuard AI")

user = st.session_state.logged_in_user

st.sidebar.success(
    f'Welcome, {user["name"]}'
)

st.sidebar.caption(user["email"])

if st.sidebar.button("🚪 Logout", use_container_width=True):

    st.session_state.logged_in_user = None

    st.session_state.secure_chat_messages = []
    st.session_state.secure_chat_pending = None

    st.rerun()


st.sidebar.divider()

pages = [

    "Dashboard",

    "Security Scanner",

    "Document Scanner",

    "Scan History",

    "Privacy Analytics",

    "Live Threat Monitor",

    "Data Leakage Prevention",

    "Password Strength Analyzer",

    "Core Privacy Engine",

    "Secure AI Chat",

    "About"
]

selected_page = st.sidebar.radio(
    "Navigation",
    pages
)


# =====================================================
# 23. DASHBOARD
# =====================================================

if selected_page == "Dashboard":

    st.title("📊 Dashboard")

    st.write(
        "Welcome to your PrivacyGuard AI dashboard."
    )

    history = st.session_state.history

    total_scans = len(history)

    total_findings = sum(
        item["Findings"] for item in history
    )

    critical_scans = sum(
        item["Risk Level"] == "Critical"
        for item in history
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Scans", total_scans)

    col2.metric("Sensitive Findings", total_findings)

    col3.metric("Critical Scans", critical_scans)

    st.divider()

    st.subheader("Available Modules")

    for module in pages[1:]:

        st.markdown(f"✅ {module}")

    if history:

        st.subheader("Recent Activity")

        st.dataframe(
            pd.DataFrame(history[-5:][::-1]),
            use_container_width=True,
            hide_index=True
        )


# =====================================================
# 24. SECURITY SCANNER
# =====================================================

elif selected_page == "Security Scanner":

    st.title("🔍 Security Scanner")

    text = st.text_area(
        "Enter text to scan",
        height=220
    )

    if st.button("Scan Text"):

        if not text.strip():

            st.warning("Enter some text.")

        else:

            findings = combine_findings(
                detect_sensitive(text),
                detect_custom_rules(text)
            )

            risk = calculate_risk(findings)

            masked = mask_sensitive(text, findings)

            st.session_state.last_result = {
                "findings": findings,
                "risk": risk,
                "masked": masked
            }

            save_history(
                "Security Scanner",
                findings,
                risk
            )

    result = st.session_state.last_result

    if result:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Findings",
            len(result["findings"])
        )

        col2.metric(
            "Risk Score",
            result["risk"]["score"]
        )

        col3.metric(
            "Risk Level",
            result["risk"]["level"]
        )

        if result["findings"]:

            st.subheader("Detected Information")

            st.dataframe(
                pd.DataFrame(result["findings"]),
                use_container_width=True
            )

            st.subheader("Masked Text")

            st.code(result["masked"])

            st.download_button(
                "Download Masked Text",
                result["masked"],
                file_name="masked_text.txt"
            )

        else:

            st.success("No supported patterns detected.")


# =====================================================
# 25. DOCUMENT SCANNER
# =====================================================

elif selected_page == "Document Scanner":

    st.title("📄 Document Scanner")

    uploaded_file = st.file_uploader(
        "Upload document",
        type=["txt", "pdf", "docx"]
    )

    if uploaded_file:

        if st.button("Scan Document"):

            text = extract_text(uploaded_file)

            if text and text.strip():

                findings = combine_findings(
                    detect_sensitive(text),
                    detect_custom_rules(text)
                )

                risk = calculate_risk(findings)

                masked = mask_sensitive(text, findings)

                st.session_state.document_result = {
                    "findings": findings,
                    "risk": risk,
                    "masked": masked
                }

                save_history(
                    "Document Scanner",
                    findings,
                    risk
                )

            else:

                st.warning("No readable text found.")

    result = st.session_state.document_result

    if result:

        st.metric(
            "Detected Items",
            len(result["findings"])
        )

        st.metric(
            "Risk Level",
            result["risk"]["level"]
        )

        if result["findings"]:

            st.dataframe(
                pd.DataFrame(result["findings"]),
                use_container_width=True
            )

        st.subheader("Masked Document")

        st.code(result["masked"])

        st.download_button(
            "Download Masked Document",
            result["masked"],
            file_name="masked_document.txt"
        )


# =====================================================
# 26. SCAN HISTORY
# =====================================================

elif selected_page == "Scan History":

    st.title("📜 Scan History")

    history = st.session_state.history

    if history:

        df = pd.DataFrame(history)

        st.dataframe(
            df.iloc[::-1],
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download History CSV",
            df.to_csv(index=False),
            file_name="scan_history.csv"
        )

        if st.button("Clear History"):

            st.session_state.history = []

            st.rerun()

    else:

        st.info("No scan history available.")


# =====================================================
# 27. PRIVACY ANALYTICS
# =====================================================

elif selected_page == "Privacy Analytics":

    st.title("📈 Privacy Analytics")

    history = st.session_state.history

    if history:

        df = pd.DataFrame(history)

        col1, col2 = st.columns(2)

        col1.metric(
            "Total Scans",
            len(df)
        )

        col2.metric(
            "Total Findings",
            int(df["Findings"].sum())
        )

        st.subheader("Risk Distribution")

        risk_counts = df["Risk Level"].value_counts()

        st.bar_chart(risk_counts)

        st.subheader("Scan Findings")

        st.line_chart(
            df.set_index("Time")["Findings"]
        )

    else:

        st.info("Perform scans to view analytics.")


# =====================================================
# 28. LIVE THREAT MONITOR
# =====================================================

elif selected_page == "Live Threat Monitor":

    st.title("🚨 Live Threat Monitor")

    history = st.session_state.history

    if history:

        for item in reversed(history[-10:]):

            message = (
                f'{item["Time"]} | {item["Scan Type"]} | '
                f'{item["Findings"]} findings'
            )

            if item["Risk Level"] == "Critical":

                st.error("🔴 CRITICAL: " + message)

            elif item["Risk Level"] == "High":

                st.warning("🟠 HIGH: " + message)

            elif item["Risk Level"] == "Medium":

                st.info("🟡 MEDIUM: " + message)

            else:

                st.success("🟢 LOW: " + message)

    else:

        st.info("No scan activity available.")

    st.caption(
        "This module monitors application scan activity, "
        "not actual network traffic."
    )


# =====================================================
# 29. DATA LEAKAGE PREVENTION
# =====================================================

elif selected_page == "Data Leakage Prevention":

    st.title("🔐 Data Leakage Prevention")

    text = st.text_area(
        "Enter text to check for data leakage",
        height=220
    )

    if st.button("Check Data Leakage"):

        if not text.strip():

            st.warning("Enter some text.")

        else:

            findings = combine_findings(
                detect_sensitive(text),
                detect_custom_rules(text)
            )

            risk = calculate_risk(findings)

            masked = mask_sensitive(text, findings)

            st.session_state.dlp_result = {
                "findings": findings,
                "risk": risk,
                "masked": masked
            }

            save_history(
                "Data Leakage Prevention",
                findings,
                risk
            )

    result = st.session_state.dlp_result

    if result:

        st.metric(
            "Detected Items",
            len(result["findings"])
        )

        st.metric(
            "Risk Level",
            result["risk"]["level"]
        )

        st.subheader("Protected Text")

        st.code(result["masked"])

        st.download_button(
            "Download Protected Text",
            result["masked"],
            file_name="protected_text.txt"
        )


# =====================================================
# 30. PASSWORD STRENGTH ANALYZER
# =====================================================

elif selected_page == "Password Strength Analyzer":

    st.title("🔑 Password Strength Analyzer")

    st.info(
        "Use a fictional sample only. Never enter a real account password."
    )

    password = st.text_input(
        "Sample password",
        type="password"
    )

    if st.button("Analyze Password"):

        if password:

            checks = {

                "12 or more characters": len(password) >= 12,

                "Uppercase letters": bool(
                    re.search(r"[A-Z]", password)
                ),

                "Lowercase letters": bool(
                    re.search(r"[a-z]", password)
                ),

                "Numbers": bool(
                    re.search(r"\d", password)
                ),

                "Special characters": bool(
                    re.search(r"[^A-Za-z0-9]", password)
                )
            }

            score = sum(checks.values())

            st.progress(score / len(checks))

            st.metric(
                "Strength Characteristics",
                f"{score}/{len(checks)}"
            )

            for label, passed in checks.items():

                if passed:

                    st.success(label)

                else:

                    st.warning(label)

        else:

            st.warning("Enter a sample password.")


# =====================================================
# 31. CORE PRIVACY ENGINE
# =====================================================

elif selected_page == "Core Privacy Engine":

    st.title("🧠 Core Privacy Engine")

    st.subheader("Custom Detection Rules")

    with st.expander("Add Custom Rule"):

        rule_name = st.text_input(
            "Rule name"
        )

        rule_pattern = st.text_input(
            "Regex pattern",
            placeholder=r"EMP-\d{5}"
        )

        if st.button("Add Rule"):

            try:

                re.compile(rule_pattern)

                if rule_name.strip() and rule_pattern.strip():

                    if len(st.session_state.custom_privacy_rules) >= 20:

                        st.warning("Maximum 20 rules allowed.")

                    else:

                        st.session_state.custom_privacy_rules.append({
                            "name": rule_name.strip(),
                            "pattern": rule_pattern.strip()
                        })

                        st.success("Rule added.")

                        st.rerun()

            except re.error:

                st.error("Invalid regex pattern.")

    for index, rule in enumerate(
        st.session_state.custom_privacy_rules
    ):

        col1, col2 = st.columns([4, 1])

        col1.code(
            f'{rule["name"]}: {rule["pattern"]}'
        )

        if col2.button(
            "Remove",
            key=f"remove_{index}"
        ):

            st.session_state.custom_privacy_rules.pop(index)

            st.rerun()

    st.divider()

    text = st.text_area(
        "Enter text for complete analysis",
        height=220
    )

    if st.button("Run Privacy Engine"):

        if text.strip():

            findings = combine_findings(
                detect_sensitive(text),
                detect_custom_rules(text)
            )

            classified = classify_findings(findings)

            risk = calculate_risk(findings)

            masked = mask_sensitive(text, findings)

            recommendations = privacy_recommendations(findings)

            st.session_state.core_engine_result = {
                "findings": classified,
                "risk": risk,
                "masked": masked,
                "recommendations": recommendations
            }

            save_history(
                "Core Privacy Engine",
                findings,
                risk
            )

        else:

            st.warning("Enter text first.")

    result = st.session_state.core_engine_result

    if result:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Findings",
            len(result["findings"])
        )

        col2.metric(
            "Risk Score",
            result["risk"]["score"]
        )

        col3.metric(
            "Risk Level",
            result["risk"]["level"]
        )

        st.subheader("Classification Results")

        if result["findings"]:

            st.dataframe(
                pd.DataFrame(result["findings"]),
                use_container_width=True
            )

        st.subheader("Privacy Recommendations")

        for recommendation in result["recommendations"]:

            st.markdown(f"- {recommendation}")

        st.subheader("Masked Output")

        st.code(result["masked"])

        st.download_button(
            "Download Masked Output",
            result["masked"],
            file_name="privacy_engine_output.txt"
        )


# =====================================================
# 32. SECURE AI CHAT
# =====================================================

elif selected_page == "Secure AI Chat":

    st.title("💬 Secure AI Chat")

    st.write(
        "Ask privacy questions or analyze a resume securely."
    )

    st.info(
        "Your message is scanned locally. Review the masked "
        "preview before sending it to Gemini."
    )

    if st.button("New Chat"):

        st.session_state.secure_chat_messages = []

        st.session_state.secure_chat_pending = None

        st.rerun()

    # SHOW PREVIOUS MESSAGES

    for message in st.session_state.secure_chat_messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    # NEW MESSAGE

    prompt = st.chat_input(
        "Enter your message...",
        disabled=(
            st.session_state.secure_chat_pending is not None
        )
    )

    if prompt:

        findings = combine_findings(
            detect_sensitive(prompt),
            detect_custom_rules(prompt)
        )

        masked = mask_sensitive(prompt, findings)

        st.session_state.secure_chat_pending = {

            "masked_prompt": masked,

            "findings": findings,

            "risk": calculate_risk(findings)
        }

        st.rerun()

    pending = st.session_state.secure_chat_pending

    if pending:

        st.divider()

        st.subheader("Privacy Review")

        st.metric(
            "Sensitive Findings",
            len(pending["findings"])
        )

        st.metric(
            "Risk Level",
            pending["risk"]["level"]
        )

        st.subheader("Masked Message Preview")

        st.code(pending["masked_prompt"])

        approve_col, cancel_col = st.columns(2)

        with approve_col:

            approve = st.button(
                "Approve & Send",
                use_container_width=True
            )

        with cancel_col:

            cancel = st.button(
                "Cancel",
                use_container_width=True
            )

        if cancel:

            st.session_state.secure_chat_pending = None

            st.rerun()

        if approve:

            api_key, model_name = get_gemini_settings()

            if not api_key:

                st.error(
                    "Gemini API key is missing. "
                    "Configure GEMINI_API_KEY in Streamlit secrets."
                )

            else:

                try:

                    client = genai.Client(api_key=api_key)

                    conversation = []

                    for message in st.session_state.secure_chat_messages:

                        conversation.append({

                            "role": (
                                "user"
                                if message["role"] == "user"
                                else "model"
                            ),

                            "parts": [
                                {"text": message["content"]}
                            ]
                        })

                    conversation.append({

                        "role": "user",

                        "parts": [
                            {
                                "text": pending["masked_prompt"]
                            }
                        ]
                    })

                    with st.spinner("Generating response..."):

                        response = generate_gemini_response(
                            client,
                            model_name,
                            conversation
                        )

                    answer = response.text or ""

                    if not answer.strip():

                        answer = "No response received. Please try again."

                    else:

                        response_findings = detect_sensitive(answer)

                        answer = mask_sensitive(
                            answer,
                            response_findings
                        )

                    st.session_state.secure_chat_messages.append({

                        "role": "user",

                        "content": pending["masked_prompt"]
                    })

                    st.session_state.secure_chat_messages.append({

                        "role": "assistant",

                        "content": answer
                    })

                    st.session_state.secure_chat_pending = None

                    st.rerun()

                except Exception as error:

                    st.error(
                        f"Gemini Error: {type(error).__name__}: {error}"
                    )

    st.divider()

    if st.button("Clear Chat History"):

        st.session_state.secure_chat_messages = []

        st.session_state.secure_chat_pending = None

        st.rerun()


# =====================================================
# 33. ABOUT
# =====================================================

elif selected_page == "About":

    st.title("ℹ️ About PrivacyGuard AI")

    st.markdown("""
    ## 🛡️ PrivacyGuard AI

    PrivacyGuard AI is an intelligent privacy protection
    application built using Python and Streamlit.

    ### Features

    1. User Login and Registration
    2. Secure Password Generator
    3. Security Scanner
    4. Document Scanner
    5. Scan History
    6. Privacy Analytics
    7. Live Threat Monitor
    8. Data Leakage Prevention
    9. Password Strength Analyzer
    10. Core Privacy Engine
    11. Secure AI Chat

    ### Technologies

    - Python
    - Streamlit
    - SQLite
    - Pandas
    - Regular Expressions
    - Gemini API
    - pypdf
    - python-docx

    ### Project Objective

    To demonstrate sensitive information detection,
    privacy classification, risk scoring and data masking.

    ### Limitations

    - Regex detection may miss sensitive information.
    - Scan history is session-based.
    - OCR for scanned PDF images is not included.
    - Live Threat Monitor displays app scan events,
      not actual network traffic.
    - DLP does not block real external transfers.
    - Password strength checks are basic heuristics.
    - Public deployment requires additional authentication
      and session security.
    """)

    st.divider()

    st.caption("PrivacyGuard AI | Major Project")


# =====================================================
# 34. FOOTER
# =====================================================

st.sidebar.divider()

st.sidebar.caption("🛡️ PrivacyGuard AI")

st.sidebar.caption(
    "Privacy Protection & Sensitive Data Detection"
)
