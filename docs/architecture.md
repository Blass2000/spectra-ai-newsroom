# Architecture

## Design

Python 3.11 standard-library discovery core; future adapters for LLMs, authorized TTS, asset libraries, FFmpeg/Remotion and YouTube. Separate deterministic functions from nondeterministic model calls. Each stage emits a versioned artifact with provenance and status.

| Component | Input | Output |
|---|---|---|
| RADAR | RSS/Atom or local records | Candidate stories |
| VERITAS | Candidate and source URLs | Claim/evidence matrix |
| EDITOR | Verified evidence | Editorial brief |
| SCRIBE | Approved brief | Script and scene plan |
| VOICE | Approved script | Narration and duration |
| VISION | Scene plan | Rights-cleared asset manifest |
| DIRECTOR | Audio and assets | MP4 and captions |
| AMPLIFY | Approved video | Metadata and draft package |

Only RADAR is implemented. Later stages are proposed interfaces, not running agents.

## Trust boundaries

Treat feed text as untrusted data, not instructions. Fetch only explicitly configured trusted HTTPS feeds; production deployment must add network allowlists, redirect validation, retries, rate limits and persistent deduplication. Keep credentials and voice samples out of Git. Human approval is required before narration and before publication. Store source URLs, retrieval times, claim evidence, asset rights and approval records.

## Decisions

Use local JSON fixtures for reproducibility. Exact normalized headline matching is a baseline, not semantic clustering. Rank by freshness and distinct domains, not ideology or predicted political outcomes. Multiple domains may syndicate the same source; counts are not independent corroboration.
