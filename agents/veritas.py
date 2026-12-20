"""Evidence ledger: human-supplied assessments, not automated fact checking."""
def review(claims):
    output = []
    for claim in claims:
        if not isinstance(claim.get("text"), str) or not claim["text"].strip():
            raise ValueError("Claim text required")
        evidence = claim.get("evidence", [])
        for item in evidence:
            if not item.get("url", "").startswith(("https://", "http://")) or not item.get("excerpt", "").strip():
                raise ValueError("Evidence URL and excerpt required")
            if item.get("stance") not in ("supports", "contradicts", "context"):
                raise ValueError("Invalid evidence stance")
        stances = {item["stance"] for item in evidence}
        status = "CONFLICTING_EVIDENCE" if {"supports","contradicts"} <= stances else "SUPPORT_REPORTED" if "supports" in stances else "CONTRADICTION_REPORTED" if "contradicts" in stances else "UNVERIFIED"
        output.append({"text":claim["text"],"evidence":evidence,"status":status,"human_review_required":True})
    return output
