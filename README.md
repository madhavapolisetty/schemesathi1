# Scheme Saath

This repository contains two independent versions of the Scheme Saath government-scheme chatbot:

- [Phase 1](phase1/README.md): Gemini/API-enabled chatbot.
- [Phase 2](phase2/README.md): offline, rule-based chatbot with its own inference engine.

## Run Phase 1

```powershell
cd phase1
python -m pip install -r requirements.txt
streamlit run app.py
```

Copy `phase1/.env.example` to `phase1/.env` and add a Gemini API key to use the Phase 1 assistant.

## Run Phase 2

```powershell
cd phase2
python -m pip install -r requirements.txt
streamlit run app.py
```

Run the Phase 2 inference-engine tests from the repository root with:

```powershell
python phase2/test_engine.py
```

Each phase has its own app, data and README. The root `.gitignore` keeps local environments,
database files and secrets out of Git.
