<p align="center"><img src="assets/banner.svg" alt="SPECTRA — News intelligence, engineered." width="100%"></p>

# SPECTRA | Agentic News & Media Production Studio

**WS Engineering Lab · Tell The People Media use case**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB)
![Status](https://img.shields.io/badge/Status-RADAR%20prototype-6366F1)

An independent, human-supervised newsroom pipeline for discovering public-interest stories and producing sourced two-to-five-minute videos.

## Architecture

```mermaid
flowchart TD
 A[RADAR: discovery] --> B[VERITAS: verification]
 B --> C[EDITOR and SCRIBE: script]
 C --> D{Human editorial approval}
 D --> E[VOICE and VISION: assets]
 E --> F[DIRECTOR: composition]
 F --> G[AMPLIFY: publication package]
 G --> H{Human publication approval}
```

## Current implementation

RADAR v0.1 is a deterministic prototype that ingests local headline records or RSS/Atom feeds, groups identical normalized headlines and ranks them by freshness and number of distinct reporting domains. It does not verify claims or infer political importance.

```sh
python -m agents.radar --input examples/headlines.json --now 2026-12-20T15:00:00Z
python -m unittest discover -s tests -v
```

Live feed option: `python -m agents.radar --feed HTTPS_FEED_URL` (replace placeholder with a trusted RSS/Atom URL).

## Documentation

- [Architecture](docs/architecture.md)
- [Functional specification](docs/functional-specification.md)
- [Editorial governance](docs/editorial-governance.md)

## Roadmap

RADAR discovery → VERITAS verification → script and storyboard → authorized narration → licensed visuals and rendering → YouTube draft package.

No LLM, voice synthesis, video rendering or publishing integration is implemented yet. Synthetic fixtures are not actual news. All publication decisions remain with a human editor.

Independent personal project; no employer data or affiliation implied.
