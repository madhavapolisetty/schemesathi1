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
1. `engine.py` provides `unify()`, forward chaining and backward chaining for variable rules.
2. `knowledge_base.json` stores facts and 18 named if-then rules.
3. `chatbot.py` performs intent recognition with keywords and regular expressions.
4. The app asks for missing profile facts and explains rule/ fact matches when the user asks "why".
5. The local assistant searches scheme names and dataset text for relevant keywords.
6. It formats answers only from stored benefits, eligibility, documents, application steps, and official links.

## Inference engine
Run the focused tests:

```powershell
python test_engine.py
```

The engine supports first-order-style variables beginning with `?`, substitutions, facts,
`ge`, `le`, `eq`, `neq`, `and`-style rule bodies, forward chaining and backward chaining.

Example:

```python
success, substitution, trace = backward_chain(
    ("age_ok", "scheme_apy"),
    facts,
    rules,
)
```

To trace a proof, inspect `trace`; each item records the rule or fact used and its substitution.

## Run tests and app
```powershell
python test_engine.py
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Report
Generate `Phase2_Assignment_Report.html` and, if ReportLab is installed,
`Phase2_Assignment_Report.pdf`:

```powershell
python generate_report.py
```

## Important limitations
This is not an LLM. It cannot understand every natural-language question, invent explanations, or fetch live updates. If it cannot find a match, it says so. The included scheme dataset may need verification; always check the official government source. “Potentially eligible” is not an approval.
