"""Explainable headline heuristics; not a measure of truth or public impact."""
import re
from urllib.parse import urlsplit

RULES = {
    "US politics": r"\b(president|white house|congress|senate|senator|house speaker|governor|election|vance|trump|democrats?|republicans?)\b",
    "International politics": r"\b(iraq|kurdish|ukraine|crimean|diplomac\w*|border deal|sanctions|ceasefire|nato|foreign minister)\b",
    "Government accountability": r"\b(oversight|corruption|audit|watchdog|investigation|whistleblower|ethics)\b",
    "Courts and civil rights": r"\b(court|judge|constitution\w*|civil rights|lawsuit|supreme court|voting rights)\b",
    "Economy and public policy": r"\b(budget|tax\w*|tariffs?|inflation|federal reserve|legislation|policy|healthcare|housing)\b",
    "National security": r"\b(military|defense|intelligence agency|security|strikes|war|missile\w*)\b",
    "Technology policy": r"\b(ai regulation|technology policy|artificial intelligence regulation|antitrust|data privacy)\b",
    "Environmental accountability": r"\b(contaminat\w*|pollution|climate policy|environmental regulation|toxic spill)\b",
}
NOISE = r"\b(live score|gametracker|season finale|ending explained|box score|fantasy football|celebrity gossip)\b"
PUBLIC = r"\b(law|bill|budget|court|border|tax\w*|war|contaminat\w*|rights|election|sanctions|policy|oversight)\b"
ANGLES = {
    "US politics": "Which officials, institutions and documented decisions are involved?",
    "International politics": "Which governments or parties are involved, and what do their official statements establish?",
    "Government accountability": "What records establish responsibility, and what responses have the parties provided?",
    "Courts and civil rights": "What ruling, filing or legal provision is relevant, and what remains unresolved?",
    "Economy and public policy": "What policy mechanism is involved and who could be affected?",
    "National security": "What do official statements and independent reporting establish, and what remains disputed?",
    "Technology policy": "What regulation or documented public-policy consequence is at issue?",
    "Environmental accountability": "What do regulators, affected communities and operators report about the impact?",
}

def rank(candidates, categories=None, weights=(30,25,20,15,10), include_other=False):
    if len(weights)!=5 or any(w<0 for w in weights) or sum(weights)!=100:
        raise ValueError("Five nonnegative weights must total 100")
    enabled=set(RULES if categories is None else categories)
    output=[]
    for c in candidates:
        title=c["title"]
        if re.search(NOISE,title,re.I):
            continue
        labels=[k for k,v in RULES.items() if re.search(v,title,re.I)]
        matched=[k for k in labels if k in enabled]
        if not matched and not (include_other and not labels):
            continue
        domains={urlsplit(s["url"]).hostname for s in c["sources"]}
        domains.discard(None)
        # Aggregator URLs do not establish independent publisher coverage.
        domains.discard("news.google.com")
        factors=[100 if matched else 0, 100 if re.search(PUBLIC,title,re.I) else 25,
                 min(100,max(0,c["score"])*100/73), min(100,len(domains)*25),
                 100 if matched else 20]
        score=round(sum(w*f for w,f in zip(weights,factors))/100,2)
        output.append({**c,"categories":matched or ["Other"],"editorial_score":score,
                       "publisher_domains":sorted(domains),"score_factors":factors,
                       "angles":[f'What can original sources establish about: {title}?',
                                 ANGLES.get(matched[0] if matched else "", "What documented context matters?"),
                                 "What evidence conflicts, what remains unknown, and whose perspective is missing?"]})
    return sorted(output,key=lambda c:(-c["editorial_score"],c["title"].casefold()))
