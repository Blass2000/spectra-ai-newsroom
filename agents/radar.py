"""Deterministic candidate discovery; never a fact verification engine."""
import argparse
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit
from urllib.request import urlopen

def timestamp(value):
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        dt = parsedate_to_datetime(value)
    if dt.tzinfo is None:
        raise ValueError("Timezone required")
    return dt.astimezone(timezone.utc)

def discover(records, now):
    groups = {}
    for record in records:
        try:
            title = record["title"].strip()
            url = record["url"]
            parsed = urlsplit(url)
            domain = parsed.hostname
            dt = timestamp(record["published"])
            key = " ".join(re.findall(r"\w+", title.casefold()))
            if not key or parsed.scheme not in ("http", "https") or not domain:
                continue
            age = (now - dt).total_seconds() / 3600
            if not 0 <= age <= 48:
                continue
        except (KeyError, TypeError, ValueError, AttributeError, OverflowError):
            continue
        groups.setdefault(key, {})[url] = (title, domain, dt)
    results = []
    for key, items in groups.items():
        latest = max(v[2] for v in items.values())
        domains = sorted({v[1] for v in items.values()})
        score = round(max(0, 48 - (now-latest).total_seconds()/3600) + 5*min(len(domains),5), 2)
        results.append({"title": sorted(v[0] for v in items.values())[0],
                        "score": score, "domains": domains,
                        "sources": [{"url": u, "published": v[2].isoformat()} for u,v in sorted(items.items())],
                        "status": "UNVERIFIED", "key": key})
    return sorted(results, key=lambda r: (-r["score"], r["key"]))

def parse_feed(data):
    root = ET.fromstring(data)
    records = []
    for item in root.findall(".//item") + root.findall(".//{*}entry"):
        title = item.findtext("{*}title")
        link = item.find("{*}link")
        published = item.findtext("{*}pubDate") or item.findtext("{*}published") or item.findtext("{*}updated")
        if title and link is not None and published:
            records.append({"title": title, "url": link.get("href") or link.text, "published": published})
    return records

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input")
    source.add_argument("--feed", action="append")
    parser.add_argument("--now")
    args = parser.parse_args()
    now = timestamp(args.now) if args.now else datetime.now(timezone.utc)
    if args.input:
        with open(args.input, encoding="utf-8") as f:
            records = json.load(f)
    else:
        records = []
        for url in args.feed:
            if urlsplit(url).scheme != "https":
                parser.error("Only explicitly trusted HTTPS feeds are supported")
            with urlopen(url, timeout=15) as response:
                data = response.read(2_000_001)
                if len(data) > 2_000_000:
                    raise ValueError("Feed too large")
                records.extend(parse_feed(data))
    print(json.dumps(discover(records, now), indent=2))

if __name__ == "__main__":
    main()
