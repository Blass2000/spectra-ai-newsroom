"""Readable research records and related headline discovery; no fact verification."""
import re
from urllib.parse import urlsplit
from agents.cluster import tokens

def related(story, candidates, limit=8):
    words=tokens(story["topic"])
    known={s["url"] for s in story["sources"]}
    matches=[]
    for c in candidates:
        shared=words & tokens(c["title"])
        if len(shared)<2 or len(shared)/max(1,len(words))<0.25:
            continue
        for s in c["sources"]:
            if s["url"] not in known:
                known.add(s["url"])
                matches.append({"title":c["title"],"url":s["url"],"published":s.get("published",""),"overlap":len(shared)})
    return sorted(matches,key=lambda x:(-x["overlap"],x["title"]))[:limit]

def research_brief(story, claims, leads=()):
    lines=["SPECTRA | RESEARCH BRIEF",story["topic"],"",
           "DISCOVERY — NOT VERIFIED REPORTING"]
    for s in story["sources"]:
        lines.append(s["url"]+" | "+s.get("published",""))
    lines.extend(["","RELATED HEADLINES — UNREVIEWED LEADS"])
    for s in leads:
        lines.extend([s["title"],s["url"]])
    lines.extend(["","RESEARCH QUESTIONS",*story["angles"],"","EVIDENCE LEDGER — HUMAN REVIEW REQUIRED"])
    if not claims:
        lines.append("No reviewed evidence entered.")
    for c in claims:
        lines.append(c["text"]+" | "+c["status"])
        for e in c["evidence"]:
            lines.extend([e["stance"]+": "+e["excerpt"],e["url"]])
    return "\n".join(lines)
