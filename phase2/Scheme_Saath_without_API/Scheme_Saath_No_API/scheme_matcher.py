"""Rule-based eligibility engine. Gemini is never used to decide eligibility."""
from utils.helpers import EDUCATION, format_inr

ELIGIBLE = "Potentially eligible"
ADDITIONAL = "Additional information required"
NOT_ELIGIBLE = "Not eligible"
_ORDER = {ELIGIBLE: 0, ADDITIONAL: 1, NOT_ELIGIBLE: 2}

CONDITION_LABELS = {
    "land_owner": "owns cultivable agricultural land",
    "disability": "has a disability",
    "rural": "lives in a rural area",
    "no_pucca_house": "does not own a pucca (permanent) house",
}
PASS, FAIL, UNKNOWN = "pass", "fail", "unknown"


def _c(criterion, status, reason):
    return {"criterion": criterion, "status": status, "reason": reason}


def evaluate_scheme(scheme: dict, p: dict) -> dict:
    checks = []

    states = scheme.get("states") or ["All"]
    if "All" not in states:
        ok = p.get("state") in states
        checks.append(_c("State", PASS if ok else FAIL,
                         f"Available in {', '.join(states)}; you selected {p.get('state')}."))

    age = p.get("age")
    lo, hi = scheme.get("min_age"), scheme.get("max_age")
    if lo is not None or hi is not None:
        rng = f"{lo if lo is not None else 0}–{hi if hi is not None else 'no upper limit'} years"
        if age is None:
            checks.append(_c("Age", UNKNOWN, f"Age limit is {rng}; your age was not provided."))
        elif (lo is not None and age < lo) or (hi is not None and age > hi):
            checks.append(_c("Age", FAIL, f"Age limit is {rng}; you are {age}."))
        else:
            checks.append(_c("Age", PASS, f"Your age ({age}) is within {rng}."))

    genders = scheme.get("genders") or ["All"]
    if "All" not in genders:
        g = p.get("gender")
        if g not in ("Male", "Female"):
            checks.append(_c("Gender", UNKNOWN, f"Open to {', '.join(genders)} applicants only; please confirm."))
        elif g in genders:
            checks.append(_c("Gender", PASS, f"Open to {', '.join(genders)} applicants."))
        else:
            checks.append(_c("Gender", FAIL, f"Open to {', '.join(genders)} applicants only."))

    max_inc = scheme.get("max_income")
    if max_inc is not None:
        inc = p.get("income")
        if inc is None:
            checks.append(_c("Income", UNKNOWN, f"Annual family income limit is {format_inr(max_inc)}; income not provided."))
        elif inc > max_inc:
            checks.append(_c("Income", FAIL, f"Income limit is {format_inr(max_inc)}; yours is {format_inr(inc)}."))
        else:
            checks.append(_c("Income", PASS, f"Your income ({format_inr(inc)}) is within {format_inr(max_inc)}."))

    occs = scheme.get("occupations") or []
    if occs:
        ok = p.get("occupation") in occs
        checks.append(_c("Occupation", PASS if ok else FAIL,
                         f"Intended for: {', '.join(occs)}." + ("" if ok else f" You selected {p.get('occupation')}.")))

    cats = scheme.get("categories") or []
    if cats:
        cat = p.get("category")
        if cat in (None, "Prefer not to say"):
            checks.append(_c("Social category", UNKNOWN, f"Limited to {', '.join(cats)}; category not provided."))
        elif cat in cats:
            checks.append(_c("Social category", PASS, f"Your category ({cat}) is covered."))
        else:
            checks.append(_c("Social category", FAIL, f"Limited to {', '.join(cats)}; you selected {cat}."))

    either = scheme.get("either")
    if either:
        cat, g = p.get("category"), p.get("gender")
        by_cat = cat in either.get("categories", [])
        by_gen = g in either.get("genders", [])
        label = " or ".join(either.get("categories", []) + either.get("genders", []))
        if by_cat or by_gen:
            checks.append(_c("Category / gender", PASS, f"Open to {label} applicants; you qualify."))
        elif cat in (None, "Prefer not to say") or g not in ("Male", "Female"):
            checks.append(_c("Category / gender", UNKNOWN, f"Open to {label} applicants; please confirm."))
        else:
            checks.append(_c("Category / gender", FAIL, f"Open to {label} applicants only."))

    min_edu = scheme.get("min_education")
    if min_edu:
        edu = p.get("education")
        if edu not in EDUCATION:
            checks.append(_c("Education", UNKNOWN, f"Requires at least '{min_edu}'; education not provided."))
        elif EDUCATION.index(edu) >= EDUCATION.index(min_edu):
            checks.append(_c("Education", PASS, f"'{edu}' meets the minimum '{min_edu}'."))
        else:
            checks.append(_c("Education", FAIL, f"Requires at least '{min_edu}'; you have '{edu}'."))

    for key in scheme.get("conditions") or []:
        label = CONDITION_LABELS.get(key, key)
        ans = p.get(key, "Not sure")
        if ans == "Yes":
            checks.append(_c(key, PASS, f"Requires that you {label}; you answered Yes."))
        elif ans == "No":
            checks.append(_c(key, FAIL, f"Requires that you {label}; you answered No."))
        else:
            checks.append(_c(key, UNKNOWN, f"Requires that you {label}; please confirm."))

    fails = [c for c in checks if c["status"] == FAIL]
    unknown = [c for c in checks if c["status"] == UNKNOWN]
    if fails:
        status, shown = NOT_ELIGIBLE, fails
    elif unknown:
        status, shown = ADDITIONAL, unknown
    else:
        status, shown = ELIGIBLE, [c for c in checks if c["status"] == PASS]

    return {
        "scheme": scheme,
        "status": status,
        "checks": checks,
        "reasons": [c["reason"] for c in shown] or ["No structured restrictions apply to your profile."],
        "missing": [c["criterion"] for c in unknown],
        "other_criteria": scheme.get("other_criteria") or [],
    }


def match_schemes(schemes: list, profile: dict) -> list:
    results = [evaluate_scheme(s, profile) for s in schemes]
    results.sort(key=lambda r: (_ORDER[r["status"]], r["scheme"]["name"]))
    return results


def group_results(results: list) -> dict:
    return {k: [r for r in results if r["status"] == k] for k in (ELIGIBLE, ADDITIONAL, NOT_ELIGIBLE)}
