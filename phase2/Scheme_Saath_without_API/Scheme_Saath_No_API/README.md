# Scheme Saath — No-API Edition

A local Streamlit government-scheme finder. It uses Python rules for eligibility, SQLite for storage, and a deterministic keyword-based assistant that searches the bundled scheme dataset. It does not require Gemini, OpenAI, API keys, or an internet connection for its core features.

## Requirements
- Python 3.10 or newer
- VS Code (recommended)

## Setup on Windows
Open this folder in VS Code, open Terminal, and run:

```powershell
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
streamlit run app.py
```

The browser will open the app. If it does not, open the local URL printed in the terminal (usually http://localhost:8501).

## Project files
```text
Scheme_Saath_No_API/
├── app.py
├── chatbot.py
├── database.py
├── data_loader.py
├── helpers.py
├── scheme_matcher.py
├── schemes.json
├── requirements.txt
├── README.md
├── backend/
│   ├── __init__.py
│   ├── chatbot.py
│   ├── database.py
│   ├── data_loader.py
│   └── scheme_matcher.py
└── utils/
    ├── __init__.py
    └── helpers.py
```

## How the no-API assistant works
1. Python compares the user's profile with scheme rules.
2. The local assistant searches scheme names and dataset text for relevant keywords.
3. It formats answers from stored benefits, eligibility, documents, application steps, and official links.

## Important limitations
This is not an LLM. It cannot understand every natural-language question, invent explanations, or fetch live updates. If it cannot find a match, it says so. The included scheme dataset may need verification; always check the official government source. “Potentially eligible” is not an approval.
