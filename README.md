<p align="center"><img src="assets/banner.svg" alt="SPECTRA — News intelligence, engineered." width="100%"></p>

# SPECTRA | Agentic News & Media Production Studio

**WS Engineering Lab · Tell The People Media use case**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB)
![Status](https://img.shields.io/badge/Status-Editorial%20prototype-6366F1)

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

## Editorial Desk local preview

```sh
python -m pip install -r requirements.txt
python -m streamlit run dashboard.py --server.address 127.0.0.1
```

Start with synthetic demo or explicitly select candidate feeds. Review evidence manually, configure scripts and optionally draft with an OpenAI API key and model ID. See [setup and limitations](docs/editorial-desk.md).

## Current implementation

RADAR v0.1 is a deterministic prototype that ingests local headline records or RSS/Atom feeds, groups identical normalized headlines and ranks them by freshness and number of distinct reporting domains. It does not verify claims or infer political importance.

```sh
python -m agents.radar --input examples/headlines.json --now 2026-12-20T15:00:00Z
python -m unittest discover -s tests -v
```

Live feed option: `python -m agents.radar --feed HTTPS_FEED_URL` (replace placeholder with a trusted RSS/Atom URL).

## DIRECTOR | Production Studio

Compose static TTP-branded 1080p images from locally installed virtual studios, a preserved logo master, lower thirds, optional status indicators and static ticker copy. Export either a transparent broadcast overlay or a flattened studio still. All rendering is local, with no API, live streaming or automated publishing.

- [Production Studio operator guide](docs/production-studio.md)

## Presentation and production tools

- **Teleprompter Studio:** rehearsal of reviewed local scripts, adjustable pace, font size, mirroring and standalone offline HTML.
- **Thumbnail Designer:** 1280 × 720 branded PNGs, user-provided imagery, dark and light styles.
- **Broadcast presets:** reusable local layouts, including show copy and studio selections; no stored editorial approval.
- **Motion graphics:** transparent self-contained HTML browser overlay with animated lower thirds, logo entrance and looping headline ticker. Not MP4 video.

[Operator guide](docs/presentation-studio.md)

## Intro & Outro Studio

Create short, original TTP opening and closing motion sequences using optional local logo and studio assets. Three treatments, editable copy and 3–10 second durations produce silent 1920 × 1080 H.264 MP4 clips at 30 fps through local FFmpeg. Import the exported clips into OBS or a video editor; no automatic recording or publication.

Install updated requirements, then see the [operator guide](docs/sequence-studio.md).

## Documentation

- [Architecture](docs/architecture.md)
- [Functional specification](docs/functional-specification.md)
- [Editorial governance](docs/editorial-governance.md)

## Editorial-first MVP

RADAR discovers candidates; VERITAS records human-supplied evidence and flags conflicting assessments; EDITOR proposes research questions; SCRIBE builds configurable script assignments (2–5 minutes). These are deterministic components, not autonomous agents. Candidate feeds are disabled pending validation.

- [Editorial MVP roadmap](docs/editorial-mvp.md)
- [Source registry](config/news_sources.json)
- [Editorial profiles](config/editorial_profiles.json)

## Roadmap

P0: live discovery → evidence retrieval → editorial ideas → LLM-assisted scripts and human review.

P1: dashboard, export and SEO. P2: authorized narration, licensed visuals, rendering and distribution.

Optional LLM drafting adapter is implemented but not validated with a live API request. No voice synthesis, full-story video assembly or publishing integration is implemented. Short intro/outro MP4 rendering is available. Synthetic fixtures are not actual news. All publication decisions remain with a human editor.

Independent personal project; no employer data or affiliation implied.
