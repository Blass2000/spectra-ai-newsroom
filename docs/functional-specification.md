# Functional specification — RADAR v0.1

Goal: surface timely candidate stories for human editorial review.

| ID | Requirement | Acceptance |
|---|---|---|
| FR-01 | Ingest JSON or configured HTTPS RSS/Atom | Parse headline, URL, timestamp |
| FR-02 | Validate records | Reject blank titles, non-HTTP(S) links and missing timezone |
| FR-03 | Group normalized identical headlines | Case and punctuation variations group |
| FR-04 | Rank candidates | Freshness and distinct domains; deterministic tie break |
| FR-05 | Preserve provenance | Return URLs and timestamps |
| FR-06 | Require editorial review | Every result marked unverified |
| FR-07 | Support reproducible runs | Explicit reference time and synthetic fixture |

Score = max(0, 48 - age in hours) + 5 × min(distinct domains, 5). Exclude future records and records older than 48 hours. This heuristic is uncalibrated and is not a truth, political importance or audience prediction score.

Future requirements: claim-level verification, script duration 2–5 minutes, authorized narration, licensed media, caption alignment, human approval and draft-only publication.
