

import streamlit as st

from modules.detector import detect_pii
from modules.masker import mask_text
from modules.risk_score import calculate_risk


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="PrivacyGuard AI",
    page_icon="🛡️",
    layout="wide"
)


# ==========================================
# OPTIONAL SPACY MODEL
# ==========================================

@st.cache_resource(show_spinner=False)
def load_spacy_model():
    import spacy
    return spacy.load("en_core_web_sm")


def get_nlp_model():
    try:
        return load_spacy_model()
    except (ImportError, OSError):
        return None


# ==========================================
# CUSTOM DESIGN
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #0b1120;
    color: white;
}

.main-title {
    font-size: 42px;
    font-weight: bold;
    color: #38bdf8;
}

.subtitle {
    font-size: 18px;
    color: #cbd5e1;
}

.stTextArea textarea {
    background-color: #172033;
    color: white;
    border-radius: 10px;
}

div.stButton > button {
    background-color: #0284c7;
    color: white;
    border-radius: 10px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🛡️ PrivacyGuard AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'An India-Focused AI Privacy Protection Platform'
    '</div>',
    unsafe_allow_html=True
)

st.divider()

st.subheader("🔐 Protect Your AI Prompts")

st.write(
    "Scan your text for sensitive personal information "
    "before sharing it with AI tools."
)


# ==========================================
# TEXT INPUT
# ==========================================

user_text = st.text_area(
    "Enter your prompt:",
    height=220,
    placeholder=(
        "Example: My name is Rahul and my email "
        "is rahul@example.com."
    )
)


# ==========================================
# SCAN BUTTON
# ==========================================

if st.button("🔍 Scan My Prompt", use_container_width=True):

    if not user_text.strip():

        st.warning("Please enter some text before scanning.")

    else:

        try:

            with st.spinner("Scanning your text..."):

                # Load optional spaCy model
                nlp = get_nlp_model()

                # 1. Detect sensitive information
                if nlp is not None:
                    detected_entities = detect_pii(
                        user_text,
                        nlp=nlp
                    )
                else:
                    detected_entities = detect_pii(user_text)

                # 2. Mask sensitive information
                masked_text = mask_text(
                    user_text,
                    detected_entities
                )

                # 3. Calculate privacy risk
                risk = calculate_risk(
                    detected_entities
                )

            st.success("Privacy scan completed!")

            st.divider()

            # ======================================
            # RISK ASSESSMENT
            # ======================================

            st.subheader("📊 Privacy Risk Assessment")

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Risk Score",
                    f"{risk['score']}/100"
                )

            with col2:
                st.metric(
                    "Risk Level",
                    risk["level"]
                )

            score_value = max(
                0,
                min(int(risk["score"]), 100)
            )

            st.progress(score_value / 100)

            if risk["level"] == "High":
                st.error(risk["message"])

            elif risk["level"] == "Medium":
                st.warning(risk["message"])

            else:
                st.success(risk["message"])

            # ======================================
            # DETECTION RESULTS
            # ======================================

            st.divider()

            st.subheader("🔎 Detected Information")

            if detected_entities:

                display_results = []

                for item in detected_entities:

                    start = item["start"]
                    end = item["end"]

                    detected_value = user_text[start:end]

                    display_results.append({
                        "Entity Type": item["label"],
                        "Detected Text": detected_value,
                        "Start": start,
                        "End": end
                    })

                st.dataframe(
                    display_results,
                    use_container_width=True,
                    hide_index=True
                )

                st.info(
                    f"{len(detected_entities)} sensitive "
                    "entity/entities detected."
                )

            else:

                st.success(
                    "No sensitive information detected."
                )

            # ======================================
            # MASKED OUTPUT
            # ======================================

            st.divider()

            st.subheader("🛡️ Protected Text")

            st.text_area(
                "Your masked prompt:",
                value=masked_text,
                height=220,
                disabled=True
            )

            st.download_button(
                label="📥 Download Protected Text",
                data=masked_text,
                file_name="protected_prompt.txt",
                mime="text/plain",
                use_container_width=True
            )

            st.caption(
                "Review the masked text before sharing it. "
                "Automated detection may miss sensitive information."
            )

            if nlp is None:
                st.warning(
                    "spaCy English model is unavailable. "
                    "Basic detection is still enabled."
                )

        except Exception as e:

            st.error(
                f"An error occurred during scanning: {e}"
            )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption("PrivacyGuard AI | Detect • Mask • Protect")
st.caption("PrivacyGuard AI | Development Version 1.2")
