"""Local, no-API assistant for Scheme Saath.
It searches the bundled scheme dataset and builds deterministic responses.
"""
import re

SETUP_MESSAGE = "The local assistant is ready. No API key is required."

class SchemeChatbot:
    def __init__(self, api_key=None, model=None):
        self.error = None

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
