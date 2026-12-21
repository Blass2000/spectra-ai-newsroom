"""Create editorial assignments from discovery candidates."""
def ideas(candidates, limit=5):
    if type(limit) is not int or limit < 1:
        raise ValueError("Positive integer limit required")
    return [{"topic":c["title"],"sources":c["sources"],"discovery_score":c["score"],
             "angles":c.get("angles",["What happened and what remains unknown?", "What is the relevant policy or historical context?", "What documented impacts and perspectives should be examined?"]),
             "categories":c.get("categories",[]),"editorial_score":c.get("editorial_score"),
             "status":"RESEARCH_REQUIRED"} for c in candidates[:limit]]
