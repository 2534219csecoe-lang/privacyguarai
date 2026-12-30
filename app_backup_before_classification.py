
import streamlit as st
import html
from datetime import datetime
from modules.detector import detect_pii
from modules.masker import mask_text
from modules.risk_score import calculate_risk
from assistant import render_assistant

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="PrivacyGuardAI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

* {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #080e19;
    color: #e8edf5;
}

[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1450px;
    padding: 2rem 3rem 3rem;
}

[data-testid="stSidebar"] {
    background: #0c1524;
    border-right: 1px solid #1d2a3d;
}

[data-testid="stSidebar"] > div {
    padding-top: 2rem;
}

.brand {
    font-size: 25px;
    font-weight: 800;
    color: #f1f5f9;
    padding: 5px 0 25px;
}

.brand span {
    color: #35d6a0;
}

.sidebar-label {
    color: #71839b;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
    margin: 20px 0 10px;
}

.sidebar-info {
    background: #142438;
    border: 1px solid #263a50;
    padding: 15px;
    border-radius: 12px;
    color: #b6c7d9;
    font-size: 12px;
    line-height: 1.7;
    margin-top: 30px;
}

.hero {
    background: linear-gradient(115deg, #112c36, #10233a 65%, #17223c);
    border: 1px solid #244454;
    border-radius: 20px;
    padding: 34px 38px;
    margin-bottom: 28px;
}

.hero-tag {
    color: #45dfac;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 15px;
}

.hero h1 {
    color: #f5f8fc;
    font-size: 36px;
    font-weight: 800;
    margin: 0 0 12px;
}

.hero h1 span {
    color: #43dca9;
}

.hero p {
    color: #a8b9ca;
    font-size: 14px;
    line-height: 1.8;
}

.section-title {
    font-size: 20px;
    font-weight: 700;
    color: #f0f4fa;
    margin-bottom: 5px;
}

.section-subtitle {
    color: #8193a9;
    font-size: 12px;
    margin-bottom: 20px;
}

.metric-card {
    background: linear-gradient(145deg, #142338, #101c2d);
    border: 1px solid #263951;
    border-radius: 15px;
    padding: 19px;
    min-height: 140px;
}

.metric-icon {
    font-size: 20px;
    margin-bottom: 14px;
}

.metric-label {
    color: #91a3b9;
    font-size: 12px;
    margin-bottom: 7px;
}

.metric-value {
    color: #f5f8fc;
    font-size: 30px;
    font-weight: 800;
}

.metric-caption {
    color: #7389a1;
    font-size: 10px;
    margin-top: 5px;
}

.panel {
    background: #101c2c;
    border: 1px solid #24364c;
    border-radius: 16px;
    padding: 23px;
    margin: 15px 0;
}

.panel-title {
    color: #f1f5f9;
    font-size: 16px;
    font-weight: 700;
    margin-bottom: 6px;
}

.panel-desc {
    color: #8193a9;
    font-size: 11px;
    margin-bottom: 18px;
}

div[data-testid="stTextArea"] textarea {
    background: #0b1422 !important;
    color: #e7edf5 !important;
    border: 1px solid #30445d !important;
    border-radius: 11px !important;
    font-size: 13px !important;
    line-height: 1.8 !important;
}

.stButton > button {
    background: linear-gradient(100deg, #25b987, #36d6a0);
    color: #061b17 !important;
    border: none;
    border-radius: 9px;
    min-height: 44px;
    font-weight: 800;
}

.masked-box {
    background: #091522;
    border: 1px solid #29465a;
    border-radius: 11px;
    padding: 18px;
    color: #69ddb2;
    font-size: 13px;
    line-height: 2;
    overflow-wrap: anywhere;
    white-space: pre-wrap;
}

.risk-box {
    background: #111f31;
    border: 1px solid #30445d;
    border-radius: 14px;
    padding: 20px;
    text-align: center;
}

.risk-score {
    font-size: 43px;
    font-weight: 800;
    margin: 10px 0;
}

.pii-row {
    background: #182638;
    border: 1px solid #30445b;
    border-radius: 9px;
    padding: 13px 15px;
    margin: 8px 0;
}

.pii-type {
    color: #45dca9;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1px;
}

.footer {
    text-align: center;
    color: #62758b;
    font-size: 11px;
    padding: 35px 0 10px;
    border-top: 1px solid #1e2d40;
    margin-top: 40px;
}

@media(max-width: 768px) {
    .block-container {
        padding: 1rem;
    }

    .hero {
        padding: 25px 20px;
    }

    .hero h1 {
        font-size: 27px;
    }
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "history" not in st.session_state:
    st.session_state.history = []

if "scan_result" not in st.session_state:
    st.session_state.scan_result = None


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown(
        '<div class="brand">🛡 PrivacyGuard<span>AI</span></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-label">MAIN MENU</div>',
        unsafe_allow_html=True
    )

with st.sidebar:
    page = st.radio(
        "",
        [
            "🏠 Dashboard",
            "🔍 Text Scanner",
            "📊 Scan History",
            "📈 Privacy Analytics",
            "⚙️ Settings",
            "🤖 AI Copilot"
        ],
        index=0
    )
   

    st.markdown(
        '<div class="sidebar-label">SYSTEM STATUS</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="sidebar-info">
        🟢 <b>Application Active</b><br>
        Privacy Protection Ready<br>
        <span style="color:#728ba1">Version 2.0.0</span>
    </div>
    """, unsafe_allow_html=True)


# --------------------------------------------------
# ANALYSIS FUNCTION
# --------------------------------------------------

def analyze_text(text):

    findings = detect_pii(text)

    masked_text = mask_text(text, findings)

    risk = calculate_risk(findings)

    # Store only privacy-safe summary.
    safe_findings = [
        {
            "label": item["label"],
            "source": item["source"]
        }
        for item in findings
    ]

    return {
        "count": len(findings),
        "masked_text": masked_text,
        "risk": risk["score"],
        "level": risk["level"],
        "message": risk["message"],
        "findings": safe_findings,
        "timestamp": datetime.now().strftime(
            "%d %b %Y, %I:%M %p"
        )
    }


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "🏠 Dashboard":

    st.markdown("""
    <div class="hero">
        <div class="hero-tag">
            ✦ INTELLIGENT DATA PROTECTION PLATFORM
        </div>
        <h1>Your Data. Your Privacy.<br>
        <span>Always Protected.</span></h1>
        <p>
        Discover sensitive information, reduce privacy risks
        and protect your personal data with PrivacyGuardAI.
        </p>
    </div>
    """, unsafe_allow_html=True)

    history = st.session_state.history

    total_scans = len(history)

    total_pii = sum(
        item["count"] for item in history
    )

    c1, c2, c3 = st.columns(3)

    metrics = [
        (c1, "🛡️", "Total Scans", total_scans),
        (c2, "🔍", "PII Detected", total_pii),
        (c3, "🔒", "Data Masked", total_pii)
    ]

    for col, icon, label, value in metrics:

        with col:

            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-icon">{icon}</div>
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
                <div class="metric-caption">
                    Session statistics
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button(
        "🔍 Open Text Scanner",
        use_container_width=True
    ):
        st.session_state.scan_result = None
        st.rerun()


# --------------------------------------------------
# TEXT SCANNER
# --------------------------------------------------

elif page == "🔍 Text Scanner":

    st.markdown("""
    <div class="hero">
        <div class="hero-tag">✦ SECURE TEXT ANALYSIS</div>
        <h1>Privacy <span>Scanner</span></h1>
        <p>
        Paste your text and let PrivacyGuardAI identify
        sensitive information.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">Input Workspace</div>'
        '<div class="section-subtitle">'
        'Your text is analyzed locally by the detection modules.'
        '</div>',
        unsafe_allow_html=True
    )

    user_text = st.text_area(
        "Text Input",
        height=210,
        placeholder=(
            "Paste text here...\n\n"
            "Example: Email user@example.com"
        ),
        key="scanner_input"
    )

    st.caption(f"Characters: {len(user_text)}")

    if st.button(
        "🛡 Scan Now",
        use_container_width=True
    ):

        if not user_text.strip():

            st.warning("Please enter some text first.")

        elif len(user_text) > 10000:

            st.error("Maximum text length is 10,000 characters.")

        else:

            try:

                result = analyze_text(user_text)

                st.session_state.scan_result = result

                st.session_state.history.append(result)

                st.success("Analysis completed successfully.")

            except Exception:

                st.error(
                    "Analysis failed. Please check the application "
                    "configuration and try again."
                )

    result = st.session_state.scan_result

    if result:

        st.markdown("---")

        st.markdown(
            '<div class="section-title">Analysis Results</div>',
            unsafe_allow_html=True
        )

        c1, c2, c3 = st.columns(3)

        metrics = [
            (c1, "🔍", "PII Detected", result["count"]),
            (c2, "🔒", "Data Masked", result["count"]),
            (c3, "⚡", "Risk Score", f'{result["risk"]}/100')
        ]

        for col, icon, label, value in metrics:

            with col:

                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-icon">{icon}</div>
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                    <div class="metric-caption">Scan result</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        left, right = st.columns(2)

        with left:

            st.markdown(
                '<div class="panel-title">'
                '🔎 Detected Information Categories</div>',
                unsafe_allow_html=True
            )

            if result["findings"]:

                for item in result["findings"]:

                    label = html.escape(item["label"])
                    source = html.escape(item["source"])

                    st.markdown(f"""
                    <div class="pii-row">
                        <div class="pii-type">{label}</div>
                        <div class="metric-caption">
                            Detection source: {source}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

            else:

                st.success("No supported PII patterns detected.")

        with right:

            risk = result["risk"]

            color = (
                "#ff6b6b" if risk >= 70
                else "#f3b65e" if risk >= 30
                else "#43dca9"
            )

            st.markdown(f"""
            <div class="risk-box">
                <div class="metric-label">
                    PRIVACY RISK LEVEL
                </div>
                <div class="risk-score" style="color:{color}">
                    {risk}<span style="font-size:17px">/100</span>
                </div>
                <div style="color:{color};font-weight:700">
                    {html.escape(result["level"])}
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.progress(risk / 100)

            st.caption(result["message"])

        st.markdown("<br>", unsafe_allow_html=True)

        st.markdown(
            '<div class="panel-title">'
            '🔐 Masked Text Output</div>',
            unsafe_allow_html=True
        )

        safe_output = html.escape(result["masked_text"])

        st.markdown(
            f'<div class="masked-box">{safe_output}</div>',
            unsafe_allow_html=True
        )

        st.download_button(
            "⬇ Download Masked Text",
            data=result["masked_text"],
            file_name="privacyguard_masked.txt",
            mime="text/plain",
            use_container_width=True
        )


# --------------------------------------------------
# HISTORY
# --------------------------------------------------

elif page == "📊 Scan History":

    st.markdown("""
    <div class="hero">
        <div class="hero-tag">✦ ACTIVITY CENTER</div>
        <h1>Scan <span>History</span></h1>
        <p>Review previous analysis sessions.</p>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.history:

        for index, item in enumerate(
            reversed(st.session_state.history),
            1
        ):

            st.markdown(f"""
            <div class="metric-card" style="margin-bottom:12px">
                <div class="metric-label">SCAN #{index}</div>
                <div class="metric-value" style="font-size:22px">
                    {item["count"]} PII Found
                </div>
                <div class="metric-caption">
                    Risk: {item["risk"]}/100 |
                    {html.escape(item["level"])}
                </div>
                <div class="metric-caption">
                    {html.escape(item["timestamp"])}
                </div>
            </div>
            """, unsafe_allow_html=True)

    else:

        st.info("No scan history available.")

# --------------------------------------------------
# PRIVACY ANALYTICS
# --------------------------------------------------

elif page == "📈 Privacy Analytics":

    st.title("📈 Privacy Analytics Dashboard")
    st.write("Your privacy scan statistics.")

    history = st.session_state.history

    if history:

        total_scans = len(history)
        total_pii = sum(item["count"] for item in history)
        average_risk = sum(
            item["risk"] for item in history
        ) / total_scans

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Scans", total_scans)
        col2.metric("PII Detected", total_pii)
        col3.metric("Average Risk", f"{average_risk:.1f}/100")

        st.subheader("Risk Level Distribution")

        risk_counts = {}

        for item in history:
            level = item["level"]
            risk_counts[level] = risk_counts.get(level, 0) + 1

        st.bar_chart(risk_counts)

        st.subheader("PII Detection Per Scan")

        scan_data = [
            item["count"] for item in history
        ]

        st.line_chart(scan_data)

    else:
        st.info("No scan data available. Run a scan first.")
# --------------------------------------------------
# SETTINGS
# --------------------------------------------------

elif page == "⚙️ Settings":

    st.markdown("""
    <div class="hero">
        <div class="hero-tag">✦ PREFERENCES</div>
        <h1>Application <span>Settings</span></h1>
        <p>PrivacyGuardAI configuration.</p>
    </div>
    """, unsafe_allow_html=True)

    st.write("**Application:** PrivacyGuardAI")
    st.write("**Version:** 2.0.0")
    st.write("**Framework:** Streamlit")
    st.write("**Detection:** Regex + Optional spaCy NER")

    st.info(
        "Scan history is stored only in the current Streamlit session."
    )

    if st.button("Clear Scan History"):

        st.session_state.history = []
        st.session_state.scan_result = None

        st.success("Session history cleared.")

        st.rerun()

# --------------------------------------------------
# AI COPILOT
# --------------------------------------------------

elif page == "🤖 AI Copilot":
    st.title("🤖 PrivacyGuard AI Copilot")
    render_assistant()
# --------------------------------------------------

st.markdown("""
<div class="footer">
    🛡 PrivacyGuardAI |
    Intelligent Privacy Protection
    <br>
    Protecting information, one scan at a time.
</div>
""", unsafe_allow_html=True)