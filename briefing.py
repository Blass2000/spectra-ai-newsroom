"""Opt-in local feed pilot; outputs discovery ideas, not verified news."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen, Request
from agents.radar import parse_feed, discover
from agents.editor import ideas
from agents.cluster import cluster

def run(registry, fetch, now, limit=5):
    records, health = [], []
    for source in registry:
        url = source.get("url")
        if not url or not url.startswith("https://"):
            continue
        try:
            items = parse_feed(fetch(url))
            records.extend(items)
            health.append({"source":source["name"],"parsed":len(items),"status":"parsed" if items else "empty"})
        except Exception as exc:
            health.append({"source":source["name"],"status":"error","error":type(exc).__name__})
    candidates = cluster(discover(records, now))
    return {"as_of":now.isoformat(),"health":health,"candidate_count":len(candidates),"raw_count":len(records),"candidates":candidates,"ideas":ideas(candidates,limit),"notice":"Unverified discovery only; review sources and relevance before scripting."}

def fetch(url):
    with urlopen(Request(url,headers={"User-Agent":"SPECTRA local RSS pilot/0.1"}),timeout=12) as response:
        data=response.read(2_000_001)
        if len(data)>2_000_000:
            raise ValueError("Feed too large")
        return data

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot",action="store_true",help="Explicitly opt in to candidate feed requests after reviewing usage terms")
    p.add_argument("--limit",type=int,default=5)
    args=p.parse_args()
    if not args.pilot:
        p.error("Review feed terms and use --pilot to opt in")
    registry=json.loads(Path("config/news_sources.json").read_text(encoding="utf-8"))
    print(json.dumps(run(registry,fetch,datetime.now(timezone.utc),args.limit),indent=2))

if __name__=="__main__":
    main()
