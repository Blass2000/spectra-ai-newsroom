# Live editorial pilot

Run from the repository root with Python 3.11+. Review each provider's feed terms before making requests.

```sh
python -m unittest discover -s tests -v
python briefing.py --pilot --limit 5
```

The explicit pilot flag attempts configured HTTPS candidate endpoints even though the registry keeps them disabled for production. Do not expose this local CLI as a network service. Only use trusted configuration; redirect allowlisting and production network hardening remain outstanding.

Output includes UTC run time, per-source parsing/error diagnostics, candidate count and up to five research assignments with source URLs. A parsed feed is not necessarily fresh or licensed for reuse. Exact normalized headline grouping is not semantic clustering; general feeds can return nonpolitical stories. Human review of relevance and claims is mandatory.

Candidate feed URLs were identified using public feed directories (Seven Lights and Feeder); they are not independently validated. No automated scheduling, article retrieval, fact checking or script generation is enabled. Do not commit live article content or credentials.
