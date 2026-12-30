# 🛡️ PrivacyGuard AI – Smart Privacy Protection System

PrivacyGuard AI is a Python-based privacy protection web application developed using Streamlit. It helps users detect sensitive information, understand privacy risks, and protect confidential data by masking personal details.

The main aim of this project is to reduce the accidental sharing of personal information in text, documents, and AI chat prompts.

## 📌 Problem Statement

In today's digital world, people share personal information through documents, websites, online platforms, and AI tools. This information may include names, email addresses, phone numbers, passwords, addresses, and financial details.

Many users are unaware that sharing such information can create privacy risks. There is a need for a simple system that can identify sensitive information and help users protect it before sharing.

## 💡 Proposed Solution

PrivacyGuard AI provides a single platform to scan text and documents, detect sensitive information, calculate privacy-risk scores, and mask confidential details.

It also includes password-strength analysis and a Secure AI Chat feature that checks prompts before sending them to Google's Gemini API.

## ✨ Features

- **Dashboard:** Displays an overview of privacy activities.
- **Security Scanner:** Detects sensitive information in entered text.
- **Document Scanner:** Scans TXT, PDF, and DOCX files.
- **Scan History:** Stores scan details during the current session.
- **Privacy Analytics:** Presents statistics about scan results.
- **Live Threat Monitor:** Checks supplied text for sensitive information.
- **Data Leakage Prevention:** Masks confidential information.
- **Password Strength Analyzer:** Checks basic password characteristics.
- **Core Privacy Engine:** Performs detection, masking, classification, and risk calculation.
- **Secure AI Chat:** Scans and masks prompts before sending them to Gemini.
- **About:** Provides project information.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Web application development |
| Regex | Sensitive information detection |
| Pandas | Data analysis |
| SQLite | User account storage |
| PyPDF | PDF text extraction |
| python-docx | DOCX text extraction |
| Gemini API | AI chatbot responses |
| HTML/CSS | Interface styling |

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the Project Folder

```bash
cd PrivacyGuard-AI
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

### 5. Install Required Libraries

```bash
pip install -r requirements.txt
```

### 6. Configure Gemini API

Add your Gemini API key using Streamlit secrets or an environment variable.

For Streamlit secrets, create:

`.streamlit/secrets.toml`

Add:

```toml
GEMINI_API_KEY = "your_api_key_here"
```

Never upload your actual API key or secrets file to GitHub.

### 7. Run the Application

```bash
streamlit run app.py
```

The application will open in your web browser.

## 🔍 How It Works

1. User registers or logs in.
2. User selects a required module.
3. User enters text or uploads a document.
4. The application scans the content.
5. Sensitive information is detected using regular expressions.
6. The system calculates a privacy-risk score.
7. Sensitive information is replaced with `[REDACTED]`.
8. The results are displayed to the user.

## 📁 Project Structure

```text
PrivacyGuard-AI/
│
├── app.py
├── requirements.txt
├── privacyguard_users.db
│
├── .streamlit/
│   └── secrets.toml
│
└── README.md
```

*The database and secrets files are generated or configured locally. Do not commit private credentials or databases containing real user information.*

## 🔐 Security and Privacy

- Passwords are stored as PBKDF2-HMAC-SHA256 hashes with individual salts.
- Sensitive information is detected and masked before protected content is displayed.
- Secure AI Chat provides a review and approval step before sending a masked prompt to Gemini.
- API keys should be stored securely and never shared publicly.

## 🚀 Future Improvements

- Add OCR support for scanned documents and images.
- Improve sensitive information detection accuracy.
- Add permanent scan history.
- Support more document formats.
- Improve privacy-risk analysis.
- Add more privacy recommendations.

## ⚠️ Limitations

- Regex-based detection may miss some sensitive information.
- Some normal text may be incorrectly detected.
- Image-only PDFs require OCR.
- Scan history is currently stored in session state.
- Risk scores are based on predefined rules and are estimates.
- The application does not guarantee complete data protection.

## 🎯 Project Objective

The objective of PrivacyGuard AI is to make users more aware of data privacy and provide an easy way to identify and protect confidential information.

## 👩‍💻 Developed As

An educational Python and Streamlit major project demonstrating privacy protection, sensitive-data detection, document scanning, data masking, authentication, and AI integration.

---

**PrivacyGuard AI – Detect. Analyse. Protect.**
