
import streamlit as st

CATEGORY_WEIGHTS = {
    "credit_card": 20,
    "bank_account": 20,
    "pan": 20,
    "passport": 20,
    "aadhaar": 20,
    "ifsc": 15,
    "phone": 10,
    "email": 10,
    "person": 5,
    "org": 5,
    "gpe": 5,
    "date": 10
}


def build_scan_summary(detections):

    categories = {}

    for item in detections or []:

        category = str(
            item.get("category")
            or item.get("label")
            or "unknown"
        ).lower()

        categories[category] = (
            categories.get(category, 0) + 1
        )

    total = sum(categories.values())

    score = min(
        100,
        sum(
            count * CATEGORY_WEIGHTS.get(category, 5)
            for category, count in categories.items()
        )
    )

    level = (
        "High" if score >= 60
        else "Medium" if score >= 25
        else "Low"
    )

    return {
        "total": total,
        "categories": categories,
        "risk_score": score,
        "risk_level": level
    }


def answer_question(question, summary=None):

    question = (question or "").lower().strip()

    if summary is None:
        summary = {
            "total": 0,
            "categories": {},
            "risk_score": 0,
            "risk_level": "Unknown"
        }

    total = summary["total"]
    categories = summary["categories"]

    if not question:
        return "Please enter a question."

    if any(word in question for word in [
        "hello", "hi", "hey", "namaste"
    ]):
        return "Hello! Welcome to PrivacyGuard AI."

    if any(word in question for word in [
        "scan", "detect", "found", "pii"
    ]):

        if total == 0:
            return "No scan findings available. Please scan a document first."

        details = "\n".join(
            f"- {name}: {count}"
            for name, count in categories.items()
        )

        return (
            f"Detected {total} sensitive items.\n\n"
            f"Categories:\n{details}\n\n"
            f"Risk: {summary['risk_level']}\n"
            f"Score: {summary['risk_score']}/100"
        )

    if any(word in question for word in [
        "risk", "safe", "secure"
    ]):

        return (
            f"Your estimated risk is {summary['risk_level']} "
            f"({summary['risk_score']}/100)."
            if total else
            "No scan results are available to assess."
        )

    if any(word in question for word in [
        "mask", "protect", "hide"
    ]):

        return (
            "Mask financial details, government IDs, "
            "phone numbers, emails and personal addresses "
            "before sharing documents."
        )

    if any(word in question for word in [
        "what is pii", "explain pii"
    ]):

        return (
            "PII means Personally Identifiable Information. "
            "It includes names, phone numbers, emails and "
            "government identification numbers."
        )

    return (
        "I can explain PII detection, scan results, "
        "privacy risks and masking recommendations."
    )


def render_assistant():

    st.title("🛡️ PrivacyGuard AI Assistant")

    if "pg_assistant_messages" not in st.session_state:
        st.session_state.pg_assistant_messages = []

    summary = st.session_state.get(
        "privacyguard_scan_summary"
    )

    for message in st.session_state.pg_assistant_messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Ask your privacy question...")

    if prompt:

        st.session_state.pg_assistant_messages.append({
            "role": "user",
            "content": prompt
        })

        response = answer_question(prompt, summary)

        st.session_state.pg_assistant_messages.append({
            "role": "assistant",
            "content": response
        })

        st.rerun()

    st.divider()
    st.subheader("Voice Assistant")

    try:
        from streamlit_mic_recorder import mic_recorder
        import speech_recognition as sr
        import io

        audio = mic_recorder(
            start_prompt="Start Recording",
            stop_prompt="Stop Recording",
            key="privacyguard_voice"
        )

        if audio and audio.get("bytes"):

            recognizer = sr.Recognizer()

            with sr.AudioFile(
                io.BytesIO(audio["bytes"])
            ) as source:

                recorded = recognizer.record(source)

            language = st.selectbox(
                "Language",
                ["en-IN", "hi-IN"]
            )

            if st.button("Convert Voice to Text"):

                try:
                    spoken = recognizer.recognize_google(
                        recorded,
                        language=language
                    )

                    st.write("Recognized:", spoken)

                    st.session_state.pg_assistant_messages.append({
                        "role": "user",
                        "content": spoken
                    })

                    st.session_state.pg_assistant_messages.append({
                        "role": "assistant",
                        "content": answer_question(spoken, summary)
                    })

                    st.rerun()

                except Exception as error:
                    st.error(str(error))

    except ImportError:
        st.info("Install optional voice dependencies to enable voice input.")

    try:
        from gtts import gTTS
        import io

        if st.session_state.pg_assistant_messages:

            if st.button("Speak Latest Response"):

                latest = st.session_state.pg_assistant_messages[-1]["content"]

                language = st.selectbox(
                    "Speech language",
                    ["en", "hi"]
                )

                audio_buffer = io.BytesIO()

                gTTS(
                    latest,
                    lang=language
                ).write_to_fp(audio_buffer)

                st.audio(
                    audio_buffer.getvalue(),
                    format="audio/mp3"
                )

    except ImportError:
        st.info("Install gTTS to enable spoken responses.")
