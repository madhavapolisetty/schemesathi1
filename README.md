# 🇮🇳 Scheme Saath — Your Government Scheme Finder

An AI-assisted Streamlit app that helps Indian citizens discover Central and State Government schemes they may be eligible for.

## Features
- Profile form (age, gender, state, income, occupation, education, category) — no Aadhaar/bank details requested
- **Rule-based Python eligibility engine**: *Potentially eligible*, *Additional information required*, *Not eligible*, each with reasons
- Scheme cards with benefits, documents, how to apply, official link and source link
- Gemini-powered summary and chat assistant that only uses verified data from the app
- SQLite storage loaded from `data/schemes.json`
- Graceful message when the Gemini key is missing

## Technology
Python · Streamlit · Google Gemini (`google-genai`) · SQLite · Pandas · python-dotenv

## Installation
```bash
python -m venv venv
venv\Scripts\activate        # Windows   (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

## API key
1. Create a key at https://aistudio.google.com/apikey
2. Copy `.env.example` to `.env` and set:
```
GEMINI_API_KEY=your_api_key_here
```
Never commit `.env`. Optionally set `GEMINI_MODEL` (default `gemini-2.5-flash`).

## Run
```bash
streamlit run app.py
```

## Project structure
```
app.py                  Streamlit UI
backend/chatbot.py      Gemini integration
backend/scheme_matcher.py  Rule-based eligibility engine
backend/database.py     SQLite layer
backend/data_loader.py  schemes.json -> SQLite
data/schemes.json       Scheme dataset
utils/helpers.py        Validation, formatting, constants
```

## Data accuracy
The starter dataset is compiled from public scheme descriptions and is marked **not yet verified** (`last_verified: null`). Before real use, check each entry against myScheme.gov.in and the department website, then fill in `last_verified` and update `verification_status`. Final eligibility is always decided by the relevant government authority.
