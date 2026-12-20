"""Conservative lexical grouping; not semantic verification."""
import re
STOP=set("the a an of to in on for and is as at by with from after".split())
def tokens(title):
    return set(re.findall(r"\w+",title.casefold()))-STOP
def cluster(candidates):
    groups=[]
    for c in candidates:
        words=tokens(c["title"])
        match=next((g for g in groups if len(words & tokens(g["title"]))>=4 and len(words & tokens(g["title"]))/max(1,len(words | tokens(g["title"])))>=0.65),None)
        if match is None:
            groups.append({**c,"sources":list(c["sources"]),"related_titles":[c["title"]]})
        else:
            match["related_titles"].append(c["title"])
            seen={s["url"] for s in match["sources"]}
            match["sources"].extend(s for s in c["sources"] if s["url"] not in seen)
    return groups
