"""Gemini integration. Python decides eligibility; Gemini explains results."""
import json
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
for dotenv_path in (ROOT / ".env", ROOT / "_.env"):
    if dotenv_path.exists():
        load_dotenv(dotenv_path=dotenv_path, override=True)
        break

try:
    from google import genai
    from google.genai import types as genai_types
except ImportError:
    genai = None
    genai_types = None

SETUP_MESSAGE = (
    "**AI assistant is not configured yet.**\n\n"
    "1. Get a free Gemini API key at https://aistudio.google.com/apikey\n"
    "2. Put it in the project `.env` file as `GEMINI_API_KEY=your_real_key`\n"
    "3. Restart the app (`streamlit run app.py`)\n\n"
    "The scheme finder works without a key; only AI explanations and chat need it."
)

SYSTEM_PROMPT = """You are Scheme Saath, a helpful assistant that explains Indian Central and State \
Government schemes to citizens.

STRICT RULES
- Use ONLY the VERIFIED DATA below. Never invent schemes, amounts, dates, eligibility rules, documents or links.
- If something is not in the data, say you don't have verified information and point to the scheme's official website.
- Eligibility was decided by a rule-based Python engine. Never override or re-decide it. Report each scheme's \
classification exactly as given. Never call a 'Potentially eligible' scheme 'confirmed' or 'guaranteed'.
- Mention items listed under 'still_to_verify' and 'missing_info' when discussing a scheme.
- Always give the official website for any scheme you recommend or explain.
- Do not ask for Aadhaar numbers, bank details, OTPs or other sensitive data.
- Remind users that final eligibility is decided by the relevant government authority.
- Be concise, warm and clear. Use simple English; use short bullet points where helpful.
- If data has a verification_status noting it needs checking, say so."""

_KEEP = ["name", "level", "states", "description", "benefits", "eligibility_text", "other_criteria",
         "documents", "procedure", "official_website", "source_url", "last_verified", "verification_status"]

DEFAULT_MODEL = "gemini-2.0-flash"


def build_context(schemes: list, results: list = None, profile: dict = None) -> str:
    data = {"schemes": [{k: s.get(k) for k in _KEEP} for s in schemes]}
    if profile:
        data["user_profile"] = dict(profile)
    if results:
        data["engine_results"] = [{
            "scheme": r["scheme"]["name"], "classification": r["status"], "reasons": r["reasons"],
            "missing_info": r["missing"], "still_to_verify": r["other_criteria"],
        } for r in results]
    return json.dumps(data, ensure_ascii=False)


def _is_placeholder_key(value: str) -> bool:
    if value is None:
        return True
    v = str(value).strip().lower()
    if not v:
        return True
    placeholders = {
        "your_api_key_here",
        "your_gemini_api_key_here",
        "your_real_key",
        "your_key_here",
        "replace_me",
        "changeme",
        "test_key",
        "example_key",
        "gemini_api_key",
    }
    if v in placeholders:
        return True
    if v.startswith("your_") or "replace" in v or "example" in v:
        return True
    return False


def _resolve_api_key(api_key: str = None) -> str:
    if api_key and not _is_placeholder_key(api_key):
        return api_key.strip()

    for env_name in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_GENAI_API_KEY"):
        value = (os.getenv(env_name, "") or "").strip()
        if value and not _is_placeholder_key(value):
            return value

    return ""


class SchemeChatbot:
    def __init__(self, api_key: str = None, model: str = None):
        key = _resolve_api_key(api_key)
        self.api_key = "" if _is_placeholder_key(key) else key
        self.model = model or os.getenv("GEMINI_MODEL", DEFAULT_MODEL)
        self.client, self.error = None, None

        if genai is None:
            self.error = "The `google-genai` package is missing. Run: `pip install -r requirements.txt`"
        elif not self.api_key:
            self.error = SETUP_MESSAGE
        else:
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as exc:  # noqa: BLE001
                self.error = f"Could not initialise Gemini client: {exc}"

    @property
    def available(self) -> bool:
        return self.client is not None

    def _build_gemini_contents(self, contents) -> list:
        """Convert messages list or plain string into Gemini content format."""
        if isinstance(contents, str):
            return [{"role": "user", "parts": [{"text": contents}]}]

        gemini_contents = []
        for item in contents:
            if isinstance(item, dict):
                role = item.get("role", "user")
                # Gemini uses "model" for assistant turns, not "assistant"
                gemini_role = "model" if role == "assistant" else "user"
                gemini_contents.append({
                    "role": gemini_role,
                    "parts": [{"text": item.get("content", "")}]
                })
            else:
                gemini_contents.append({"role": "user", "parts": [{"text": str(item)}]})
        return gemini_contents

    def _generate(self, contents, system: str) -> str:
        if not self.available:
            return self.error or SETUP_MESSAGE
        try:
            gemini_contents = self._build_gemini_contents(contents)

            resp = self.client.models.generate_content(
                model=self.model,
                config=genai_types.GenerateContentConfig(
                    system_instruction=system,
                    temperature=0.2,
                    max_output_tokens=600,
                ),
                contents=gemini_contents,
            )
            text = (resp.text or "").strip()
            return text or "Sorry, I could not generate a response. Please try again."
        except Exception as exc:  # noqa: BLE001
            err_type = type(exc).__name__
            err_str = str(exc)
            # Network / DNS failure — sandbox or offline
            if "getaddrinfo" in err_str or "ConnectError" in err_type or "NetworkError" in err_type or "ConnectionError" in err_type:
                return (
                    "🌐 **Network error — cannot reach Google's servers.**\n\n"
                    "The app cannot connect to `generativelanguage.googleapis.com`.\n\n"
                    "**Possible causes & fixes:**\n"
                    "- **Running inside a sandbox / restricted network:** Restart Streamlit from a normal terminal "
                    "(not inside a tool or IDE sandbox) with: `streamlit run app.py`\n"
                    "- **No internet connection:** Check your Wi-Fi or Ethernet\n"
                    "- **Firewall / VPN blocking Google:** Disable VPN or allow `googleapis.com`\n"
                    "- **Proxy required:** Set `HTTPS_PROXY` env var if your network uses a proxy"
                )
            if "API_KEY_INVALID" in err_str or "401" in err_str or "403" in err_str or "PermissionDenied" in err_type or "Unauthenticated" in err_type:
                return (
                    "❌ **Authentication failed:** The Gemini API key is invalid or expired.\n"
                    "Get a fresh key from https://aistudio.google.com/apikey, "
                    "update `GEMINI_API_KEY` in `.env`, and restart the app."
                )
            if "quota" in err_str.lower() or "ResourceExhausted" in err_type or "429" in err_str:
                return (
                    "⚠️ **Quota exceeded:** You've hit the Gemini free-tier limit. "
                    "Wait a minute and try again, or check your quota at https://aistudio.google.com."
                )
            return (f"Sorry, the AI service had a problem ({err_type}: {err_str[:120]}). "
                    "Please check your API key and internet connection, then try again.")

    def explain_results(self, profile: dict, results: list, schemes: list) -> str:
        system = SYSTEM_PROMPT + "\n\nVERIFIED DATA:\n" + build_context(schemes, results, profile)
        prompt = ("Write a short, friendly summary (max ~150 words) of the matching results: how many schemes are "
                  "potentially eligible, which need more information, and the 2-3 most relevant ones with one line "
                  "each. Do not claim confirmed eligibility.")
        return self._generate(prompt, system)

    def ask(self, question: str, history: list, schemes: list, profile: dict = None, results: list = None) -> str:
        system = SYSTEM_PROMPT + "\n\nVERIFIED DATA:\n" + build_context(schemes, results, profile)
        if not self.available:
            return self.error or SETUP_MESSAGE

        convo = []
        for m in history[-10:]:
            convo.append({"role": "user" if m["role"] == "user" else "assistant", "content": m["content"]})
        convo.append({"role": "user", "content": question})
        return self._generate(convo, system)
