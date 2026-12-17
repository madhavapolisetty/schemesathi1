"""Local, no-API assistant for Scheme Saath.
It searches the bundled scheme dataset and builds deterministic responses.
"""
import json
import re
from pathlib import Path

from engine import Rule, backward_chain, forward_chain, format_substitution

SETUP_MESSAGE = "The local assistant is ready. No API key is required."

class SchemeChatbot:
    def __init__(self, api_key=None, model=None):
        self.error = None
        base = Path(__file__).resolve().parent
        with open(base / "knowledge_base.json", encoding="utf-8") as file:
            knowledge = json.load(file)
        self.facts = [tuple(fact) for fact in knowledge["facts"]]
        self.rules = [Rule(item["name"], tuple(item["head"]), [tuple(goal) for goal in item["body"]])
                      for item in knowledge["rules"]]

    def intent(self, question):
        q = self._normalise(question)
        if re.search(r"\b(why|reason|explain why)\b", q):
            return "why"
        if re.search(r"\b(compare|comparison|difference|versus|both|vs)\b", q):
            return "compare"
        if re.search(r"\b(document|documents|paper|papers|proof|certificate)\b", q):
            return "documents"
        if re.search(r"\b(apply|application|register|registration|procedure|process|how)\b", q):
            return "apply"
        if re.search(r"\b(benefit|benefits|amount|money|pension|insurance|cover)\b", q):
            return "benefits"
        if re.search(r"\b(eligible|eligibility|qualify|qualification|criteria|who)\b", q):
            return "eligibility"
        return "description"

    @staticmethod
    def profile_facts(profile):
        if not profile:
            return []
        person = "applicant"
        facts = [
            ("profile", person),
            ("age", person, int(profile.get("age", 0))),
            ("income", person, "unknown" if profile.get("income") is None else int(profile["income"])),
            ("gender", person, profile.get("gender")),
            ("state", person, profile.get("state")),
            ("occupation", person, profile.get("occupation")),
            ("education", person, profile.get("education")),
            ("category", person, profile.get("category")),
            ("disability", person, profile.get("disability")),
            ("rural", person, profile.get("rural")),
            ("land_owner", person, profile.get("land_owner")),
            ("no_pucca_house", person, profile.get("no_pucca_house")),
        ]
        return facts

    def missing_profile_fields(self, profile):
        if not profile:
            return ["age", "state", "occupation", "gender", "income"]
        missing = []
        for field in ("age", "state", "occupation", "gender", "education", "category"):
            if profile.get(field) in (None, "", "Not sure", "Prefer not to say"):
                missing.append(field)
        if profile.get("income") is None:
            missing.append("income")
        for field in ("disability", "rural", "land_owner", "no_pucca_house"):
            if profile.get(field) in (None, "Not sure"):
                missing.append(field)
        return missing

    def explain_inference(self, profile, scheme_id=None):
        facts = self.profile_facts(profile)
        query = ("potentially_eligible", scheme_id or "?scheme")
        success, substitution, trace = backward_chain(query, facts + self.facts, self.rules)
        if not success:
            return ("No rule currently proves that you are potentially eligible "
                    "for that scheme. Missing facts or a failed age/occupation/condition branch can cause this.")
        lines = [f"Backward-chaining result: PROVED, substitution {format_substitution(substitution)}"]
        for step in trace:
            kind = step["kind"]
            if kind == "rule":
                lines.append(f"- Applied {step['rule']} to {step['clause']} "
                             f"with {format_substitution(step['substitution'])}")
            elif kind == "fact":
                lines.append(f"- Fact matched: {step['clause']}")
            elif kind == "predicate":
                lines.append(f"- Predicate matched: {step['clause']}")
        inferred, applications = forward_chain(facts + self.facts, self.rules)
        if applications:
            lines.append("Forward-chaining fired:")
            for rule_name, head, sub in applications:
                lines.append(f"- {rule_name}: {head} "
                             f"with {format_substitution(sub)}")
        return "\n".join(lines)

    @property
    def available(self):
        return True

    @staticmethod
    def _normalise(text):
        return re.sub(r"[^a-z0-9]+", " ", str(text).lower()).strip()

    def explain_results(self, profile, results, schemes):
        eligible = [r for r in results if r['status'] == 'Potentially eligible']
        more = [r for r in results if r['status'] == 'Additional information required']
        if not results:
            return "I couldn't find matching schemes in the local dataset. Please check your profile and try again."
        lines = [f"I checked your profile against {len(results)} schemes in the local database.",
                 f"\n- Potentially eligible: {len(eligible)}",
                 f"- Additional information required: {len(more)}",
                 f"- Not eligible: {len(results)-len(eligible)-len(more)}"]
        if eligible:
            lines.append("\n**Schemes to explore first:**")
            for r in eligible[:3]:
                lines.append(f"- **{r['scheme']['name']}** — {r['reasons'][0]}")
        if more:
            lines.append("\nSome schemes need more information. Open each scheme card to see what is missing.")
        lines.append("\nThese are preliminary matches, not confirmed approvals. The relevant government authority makes the final decision.")
        return "\n".join(lines)

    def ask(self, question, history, schemes, profile=None, results=None):
        q = self._normalise(question)
        if not q:
            return "Please enter a question about a government scheme."
        intent = self.intent(question)
        if intent == "why":
            if not profile:
                return ("Please complete Find Schemes first. "
                        "I will then explain the fact and rule branches that produced the result.")
            scheme_id = None
            for scheme in schemes:
                short = re.sub(r"\(.*?\)", "", scheme.get("name", ""))
                if (scheme.get("name", "").lower() in q
                        or short.lower().strip() in q):
                    scheme_id = scheme.get("id")
                    break
            explanation = self.explain_inference(profile, scheme_id)
            if results:
                relevant = [r for r in results
                            if scheme_id is None or r["scheme"].get("id") == scheme_id]
                if relevant:
                    result = relevant[0]
                    explanation += f"\n\nCurrent engine status: **{result['status']}**.\n"
                    for reason in result["reasons"]:
                        explanation += f"- {reason}\n"
            return explanation

        missing = self.missing_profile_fields(profile)
        if not profile:
            return ("I need a few profile details before checking eligibility. "
                    "Please open **Find Schemes** and enter age, state, occupation, gender and income. "
                    "Choose “Not sure” for anything you do not know.")
        if re.search(r"\b(missing|more information|need|my profile|details)\b", q) and missing:
            readable = ", ".join(missing)
            return f"To make the result more reliable, please tell me or update these fields: **{readable}**."

        if re.search(r"\b(weather|football|movie|cricket|capital|president|prime minister)\b", q):
            return ("That topic is outside the Scheme Saath domain. "
                    "I can only answer scheme facts, eligibility, documents, benefits and application procedures.")
        # Prefer exact or distinctive scheme-name matches.
        matches = []
        generic = {'pradhan', 'mantri', 'yojana', 'bharat', 'scheme', 'india', 'national', 'karnataka', 'gramin'}
        qwords = set(q.split())
        for s in schemes:
            full = self._normalise(s.get('name', ''))
            short = self._normalise(re.sub(r'\(.*?\)', '', s.get('name', '')))
            acronyms = [self._normalise(a) for a in re.findall(r'\(([^)]*)\)', s.get('name', ''))]
            if (full and full in q) or (short and short in q) or any(a and a in qwords for a in acronyms):
                matches.append(s)
        if not matches:  # fall back to distinctive (non-generic) name words
            for s in schemes:
                toks = [t for t in self._normalise(s.get('name', '')).split() if len(t) > 3 and t not in generic]
                if toks and any(t in qwords for t in toks):
                    matches.append(s)
        if not matches:
            # Search descriptions and metadata for relevant terms from the question.
            stop = {'what','which','when','where','does','this','that','with','from','have','about','tell','me','the','for','how','can','are','you','scheme','government','please'}
            terms = [w for w in q.split() if len(w) > 2 and w not in stop]
            scored=[]
            for s in schemes:
                blob=self._normalise(' '.join([str(s.get(k,'')) for k in ('name','description','benefits','eligibility_text','other_criteria','category_tag','level')]))
                score=sum(1 for w in terms if w in blob)
                if score: scored.append((score,s))
            matches=[s for _,s in sorted(scored,key=lambda x:x[0],reverse=True)[:3]]
        if not matches:
            return ("I couldn't find a relevant answer in the schemes currently stored in my local database. "
                    "Try mentioning the scheme's name, or ask about benefits, eligibility, documents or the application process. "
                    "You can also browse the official myScheme portal: https://www.myscheme.gov.in/")
        is_compare = any(w in q for w in ('compare','comparison','difference','both','vs','versus')) or len(matches)>1
        out=[]
        if is_compare:
            out.append("Here is what the local dataset says about the matching schemes:")
        for s in matches[:3]:
            out.append(f"**{s.get('name','Government scheme')}**")
            if any(w in q for w in ('benefit','amount','money','get','provide')):
                out.append(f"Benefits: {s.get('benefits','Not listed in the local dataset.')}")
            elif any(w in q for w in ('document','paper','proof','required')):
                docs=s.get('documents') or []
                out.append('Documents: ' + (', '.join(map(str,docs)) if docs else 'Not listed in the local dataset.'))
            elif any(w in q for w in ('apply','application','register','process','how')):
                out.append(f"How to apply: {s.get('procedure','Not listed in the local dataset.')}")
            elif any(w in q for w in ('eligible','eligibility','qualify','criteria','who')):
                criteria=s.get('eligibility_text') or []
                out.append('Published eligibility: ' + ('; '.join(map(str,criteria)) if criteria else 'Check the official source for detailed criteria.'))
                if s.get('other_criteria'):
                    out.append('Additional conditions to verify: ' + '; '.join(map(str,s['other_criteria'])))
            else:
                out.append(str(s.get('description','No description is available in the local dataset.')))
                out.append(f"Benefits: {s.get('benefits','Not listed.')}")
            url=s.get('official_website')
            if url: out.append(f"Official website: {url}")
            out.append(f"Data status: {s.get('verification_status','Please verify details on the official website.')}")
        out.append("\n**Note:** I answer only from the local dataset; I do not browse live government websites. Scheme details can change, and final eligibility is decided by the relevant government authority. Never share Aadhaar, bank details or OTPs here.")
        return '\n\n'.join(out)
