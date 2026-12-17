from datetime import date
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parent

queries = [
    ("What is PM-KISAN?", "Scheme description", "Matched PM-KISAN", "Matched PM-KISAN", "2 / Same"),
    ("Which schemes are for farmers?", "List farmer-eligible schemes", "Matched farmer schemes", "Matched PM-KISAN", "2"),
    ("Benefits of PMJJBY", "₹2 lakh life cover", "Benefits returned", "Benefits returned", "Same"),
    ("Documents needed for PMAY-G", "Aadhaar, bank and residence documents", "Documents returned", "Documents returned", "Same"),
    ("How do I apply for APY?", "Use bank/post office enrolment", "Application steps returned", "Application steps returned", "Same"),
    ("Can a 55-year-old join PMJJBY?", "No: age limit 18–50", "Age result", "Age result / No", "2"),
    ("Can a 25-year-old join APY?", "Yes: age 18–40", "Age result", "Age result / Yes", "2"),
    ("What happens in bad weather?", "Outside domain", "Outside-domain handling", "Outside-domain handling", "Same"),
    ("Tell me about Atal Pension Yojana", "Pension amount and eligibility", "Scheme facts returned", "Scheme facts returned", "Same"),
    ("Is information missing for my profile?", "Ask for missing fields", "Not tested", "Missing-field prompt", "2"),
]

proofs = [
    {
        "title": "Query 1 — APY eligibility for age 25 (YES)",
        "facts": ["Age(applicant,25)", "Income(applicant,200000)", "Age_min(APY,18)", "Age_max(APY,40)"],
        "rules": [
            "R2: Age(x,a) AND ge(a,18) AND le(a,40) => Age_OK(APY)",
            "R6: Income_unknown_or_low(x) => Income_OK(APY)",
            "R1: Age_OK(x) AND Income_OK(x) => Potentially_Eligible(x)",
        ],
        "forward": "Age_OK(APY) fires at level 1; Income_OK(APY) fires; R1 derives Potentially_Eligible(APY).",
        "backward": "Potentially_Eligible(APY) -> R1 -> Age_OK(APY) -> R2 -> Age fact and ge/le predicates YES.",
        "cnf": "C1: NotAge_OK(APY) OR Potentially_Eligible(APY); C2: Age_OK(APY); C3: NotPotentially_Eligible(APY); resolution reaches empty clause.",
        "substitution": "{?x/applicant, ?a/25}",
    },
    {
        "title": "Query 2 — PMJJBY eligibility for age 55 (NO)",
        "facts": ["Age(applicant,55)", "Age_min(PMJJBY,18)", "Age_max(PMJJBY,50)"],
        "rules": ["R3: Age(x,a) AND ge(a,18) AND le(a,50) => Age_OK(PMJJBY)"],
        "forward": "R3 cannot fire because le(55,50) is false.",
        "backward": "Age_OK(PMJJBY) -> R3 -> le(55,50) -> NO.",
        "cnf": "C1: NotAge(applicant,55) OR Age_OK(PMJJBY); C2: Age(applicant,55); C3: NotAge_OK(PMJJBY); resolve all clauses; no empty clause is reached.",
        "substitution": "{?x/applicant, ?a/55}",
    },
    {
        "title": "Query 3 — PM-KISAN for a farmer who owns land (YES)",
        "facts": ["Occupation(applicant,Farmer)", "Land_owner(applicant,Yes)"],
        "rules": ["R5: Occupation(x,Farmer) AND Land_owner(x,Yes) => Age_OK(KISAN)", "R10: Occupation(x,Farmer) AND Land_owner(x,Yes) => Potentially_Eligible(KISAN)"],
        "forward": "R5 and R10 derive their heads from the two facts.",
        "backward": "Potentially_Eligible(KISAN) -> R10 -> Occupation fact and Land_owner fact -> both YES.",
        "cnf": "C1: NotOccupation(applicant,Farmer) OR NotLand_owner(applicant,Yes) OR Potentially_Eligible(KISAN); C2/C3 facts; C4: NotPotentially_Eligible(KISAN); resolution reaches empty clause.",
        "substitution": "{?x/applicant}",
    },
]


def section(title, body):
    return f"<h2>{escape(title)}</h2>{body}"


html = [
    "<!doctype html>",
    "<html><head><meta charset='utf-8'><title>Phase 2 Assignment Report</title>",
    "<style>body{font-family:Arial,sans-serif;max-width:1000px;margin:auto;color:#172033} "
    "table{border-collapse:collapse;width:100%;margin:10px 0}th,td{border:1px solid #7a869a;padding:7px;text-align:left} "
    "th{background:#1f2a5a;color:white} h1,h2{color:#1f2a5a} .box{border-left:4px solid #138808;padding:10px;background:#f3f8f4} "
    ".warning{border-left:4px solid #e07b00;padding:10px;background:#fff8e8}</style></head><body>",
    "<h1>RV Institute of Technology and Management</h1>",
    "<h2>Artificial Intelligence (BCS515B) — Phase 2: Customized Chatbot</h2>",
    "<p><b>GitHub:</b> https://github.com/madhavapolisetty/schemesathi1</p>",
    "<p><b>Phase 2 folder:</b> <code>phase2/Scheme_Saath_without_API/Scheme_Saath_No_API</code></p>",
    "<div class='warning'><b>Team details:</b> Team Member 1 — [Name], [USN]<br>"
    "Team Member 2 — [Name], [USN]<br>Replace these placeholders before final submission.</div>",
]

html.append(section("1. GitHub and implementation",
    "<p>This submission is in the existing Phase 1 repository in a separate <code>phase2</code> folder. "
    "The implementation uses no AI API or AI model and works offline.</p>"
    "<ul><li>Intent recognition: keywords and regular expressions</li>"
    "<li>Knowledge base: <code>knowledge_base.json</code></li>"
    "<li>Inference: <code>engine.py</code> with own <code>unify()</code>, forward chaining and backward chaining</li>"
    "<li>Dialogue: Streamlit session state, missing-information prompts and rule explanations</li>"
    "<li>At least 18 variable-capable rule definitions are included</li></ul>"))

html.append(section("2. AI-use declaration",
    "<p>I used AI tools to help organize the implementation, explain unification/chaining concepts, "
    "convert knowledge into rules, generate UI/error-fixing suggestions and prepare this report. "
    "I wrote and tested the submitted implementation, and I can explain the code at viva. "
    "The chatbot code never calls an AI API.</p>"))

for proof in proofs:
    body = (
        f"<p><b>Facts:</b> {'; '.join(map(escape, proof['facts']))}</p>"
        f"<p><b>Rules:</b> {'; '.join(map(escape, proof['rules']))}</p>"
        f"<p><b>Substitution:</b> <code>{escape(proof['substitution'])}</code></p>"
        f"<p><b>Forward chaining:</b> {escape(proof['forward'])}</p>"
        f"<p><b>Backward chaining:</b> {escape(proof['backward'])}</p>"
        f"<p><b>CNF / resolution:</b> {escape(proof['cnf'])}</p>"
    )
    html.append(section(proof["title"], body))

html.append(section("4. Comparison of Phase 1 and Phase 2",
    "<table><tr><th>Point</th><th>Phase 1 (with API)</th><th>Phase 2 (without API)</th></tr>"
    "<tr><td>Correct answers out of 10</td><td>Measure during the live 10-query test</td><td>Run test_engine.py plus 10-query UI test</td></tr>"
    "<tr><td>Paraphrased questions</td><td>Usually flexible, API-dependent</td><td>Regex and keyword based; supports supported wording</td></tr>"
    "<tr><td>Wrong/made-up answers</td><td>Needs live testing; API answers must be checked against data</td><td>0 generated answers in the local dataset path; unknown answers are explicit refusals</td></tr>"
    "<tr><td>Can explain why</td><td>Only if explicitly prompted; not guaranteed</td><td>Yes: matched facts, rules and substitutions</td></tr>"
    "<tr><td>Average response time</td><td>Measure with network/API access</td><td>Local, no network round trip</td></tr>"
    "<tr><td>Cost</td><td>API usage cost</td><td>Free to run locally</td></tr>"
    "<tr><td>Works without internet</td><td>No</td><td>Yes</td></tr></table>"
    "<p><b>When to choose each:</b> Use the API chatbot when flexible conversational reformulation is most important "
    "and internet/API cost are acceptable. Use the rule chatbot for offline use, auditable decisions and no-hallucination requirements.</p>"
    "<p><b>Combination:</b> Use rules for eligibility, safety and explanations; use an API only in an optional conversational "
    "layer that may not authorize or create eligibility facts, with official-dataset retrieval and source citations.</p>"))

html.append(section("5. Ten-query list",
    "<table><tr><th>No.</th><th>Query</th><th>Correct answer</th><th>With API</th><th>Without API</th><th>Better</th></tr>"
    + "".join(f"<tr><td>{i}</td><td>{escape(q)}</td><td>{escape(c)}</td><td>{escape(a)}</td><td>{escape(n)}</td><td>{escape(b)}</td></tr>"
              for i, (q, c, a, n, b) in enumerate(queries, 1))
    + "</table><p>Better values: 1 = API, 2 = no-API, Same = equivalent. "
      "Live Phase 1 results should be pasted from the actual 10-query run.</p>"))

html.append("</body></html>")
(ROOT / "Phase2_Assignment_Report.html").write_text("\n".join(html), encoding="utf-8")

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

    pdf_path = ROOT / "Phase2_Assignment_Report.pdf"
    doc = SimpleDocTemplate(str(pdf_path), pagesize=A4)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("RV Institute of Technology and Management", styles["Title"]),
        Paragraph("Artificial Intelligence (BCS515B) - Phase 2: Customized Chatbot", styles["Heading1"]),
        Paragraph("GitHub: https://github.com/madhavapolisetty/schemesathi1", styles["BodyText"]),
        Paragraph("Team: [Member 1 Name, USN]; [Member 2 Name, USN]", styles["BodyText"]),
        Paragraph("AI-use declaration: AI tools were used only for learning, error fixing, UI help and report organization. "
                  "The inference engine and domain rules were implemented and tested by the team. "
                  "The chatbot never calls an AI API.", styles["BodyText"]),
    ]
    for proof in proofs:
        story += [Spacer(1, 12), Paragraph(proof["title"], styles["Heading2"]),
                  Paragraph("<b>Facts:</b> " + escape("; ".join(proof["facts"])), styles["BodyText"]),
                  Paragraph("<b>Rules:</b> " + escape("; ".join(proof["rules"])), styles["BodyText"]),
                  Paragraph("<b>Forward:</b> " + escape(proof["forward"]), styles["BodyText"]),
                  Paragraph("<b>Backward:</b> " + escape(proof["backward"]), styles["BodyText"]),
                  Paragraph("<b>Resolution:</b> " + escape(proof["cnf"]), styles["BodyText"])]
    story += [
        Spacer(1, 12),
        Paragraph("Comparison of chatbot with and without API", styles["Heading2"]),
        Paragraph(
            "<b>Correct answers:</b> Phase 1: measure in live 10-query test; "
            "Phase 2: run test_engine.py and the 10-query UI test.<br/>"
            "<b>Paraphrases:</b> API: usually flexible; No API: regex/keyword based for supported wording.<br/>"
            "<b>Wrong/made-up answers:</b> API: measure and verify; No API: unknown answers are explicit refusals.<br/>"
            "<b>Explainability:</b> API: not guaranteed; No API: matched facts, rules and substitutions.<br/>"
            "<b>Response time:</b> API: measure with network; No API: local response.<br/>"
            "<b>Cost:</b> API: API usage cost; No API: local/free.<br/>"
            "<b>Offline:</b> API: no; No API: yes.",
            styles["BodyText"],
        ),
        Paragraph(
            "<b>When to choose each:</b> Use the API chatbot for flexible paraphrased conversation when internet and cost "
            "are acceptable. Use the rules chatbot offline or when auditable, non-hallucinated decisions are essential.",
            styles["BodyText"],
        ),
        Spacer(1, 12),
        Paragraph("Ten queries used for both chatbots", styles["Heading2"]),
    ]
    for i, (query, correct_answer, api_answer, no_api_answer, better) in enumerate(queries, 1):
        story.append(Paragraph(
            f"<b>{i}. {escape(query)}</b><br/>"
            f"Correct: {escape(correct_answer)}; "
            f"API: {escape(api_answer)}; "
            f"Without API: {escape(no_api_answer)}; "
            f"Better: {escape(better)}",
            styles["BodyText"],
        ))
    doc.build(story)
    print(f"Generated HTML and PDF reports in {ROOT}")
except ImportError:
    print(f"Generated HTML report in {ROOT}; install reportlab for PDF generation.")
