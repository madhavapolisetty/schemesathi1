"""Validation, formatting and shared constants for Scheme Saath."""
import html

STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat",
    "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh",
    "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan",
    "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
    "Andaman and Nicobar Islands", "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu",
    "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry",
]
GENDERS = ["Female", "Male", "Other"]
CATEGORIES = ["General", "OBC", "SC", "ST", "EWS", "Prefer not to say"]
EDUCATION = ["Below 10th", "10th pass", "12th pass", "Graduate", "Postgraduate"]
OCCUPATIONS = [
    "Farmer", "Student", "Salaried", "Self-employed / Business", "Street Vendor",
    "Artisan / Craftsperson", "Daily Wage Worker", "Homemaker", "Unemployed", "Retired", "Other",
]
YES_NO = ["Not sure", "Yes", "No"]

DISCLAIMER = ("Scheme Saath gives guidance only. Final eligibility is decided by the relevant "
              "government authority. Always confirm details on the official website.")


def esc(text) -> str:
    """HTML-escape any value before placing it inside raw HTML."""
    return html.escape(str(text if text is not None else ""))


def safe_url(url) -> str:
    """Return the url only if it is http(s); otherwise empty string."""
    url = str(url or "").strip()
    return url if url.lower().startswith(("http://", "https://")) else ""


def format_inr(amount) -> str:
    """Format a number using Indian digit grouping, e.g. 1250000 -> ₹12,50,000."""
    if amount is None:
        return "Not provided"
    s = str(int(amount))
    if len(s) <= 3:
        return "₹" + s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return "₹" + ",".join(parts + [tail])


def validate_profile(p: dict) -> list:
    """Return a list of human-readable validation errors (empty if valid)."""
    errors = []
    age = p.get("age")
    if age is None or not isinstance(age, (int, float)) or not 0 <= age <= 120:
        errors.append("Please enter a valid age between 0 and 120.")
    if p.get("state") not in STATES:
        errors.append("Please select your state or union territory.")
    if p.get("gender") not in GENDERS:
        errors.append("Please select a gender.")
    if p.get("occupation") not in OCCUPATIONS:
        errors.append("Please select an occupation.")
    inc = p.get("income")
    if inc is not None and (not isinstance(inc, (int, float)) or inc < 0):
        errors.append("Annual family income cannot be negative.")
    return errors


def status_color(status: str) -> str:
    return {"Potentially eligible": "#138808",
            "Additional information required": "#E07B00",
            "Not eligible": "#B42318"}.get(status, "#1F2A5A")
