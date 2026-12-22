# SPECTRA Editorial Desk — User operating guide
Sprint 12 prototype | Tell The People Media

## Start
Open PowerShell:
```powershell
cd "$HOME\GitHub\spectra-ai-newsroom"
.\.venv\Scripts\python.exe -m streamlit run dashboard.py --server.address 127.0.0.1
```
Open http://127.0.0.1:8501 and keep PowerShell running.

## Daily workflow
1. Select Live RSS pilot (Synthetic demo is available for testing).
2. Select candidate feeds and editorial categories. Set story limit to 5–10. Leave Include unclassified headlines unchecked for a focused briefing.
3. Review feed usage terms, acknowledge them and click Refresh briefing. Check Source health for failures.
4. Review Editorial shortlist and select a topic. Scores are heuristic, not proof of accuracy or audience demand. Default weights: political relevance 30, public significance proxy 25, discovery 20, publisher diversity 15, editorial fit 10. Weights must total 100.
5. In Research desk, inspect original URLs, timestamps, related reporting and research questions. Read original sources. Enter claim, evidence URL, permitted notes and relationship (supports, contradicts, context); click Add evidence for each item. Download research brief if desired. Related headlines are unreviewed leads.
6. In Script studio, choose 2–5 minutes, tone and format. Suggested starting point: 3 minutes, professional newsroom, policy explainer. At 145 words/minute the target is 435 words; actual duration varies.
7. Select ChatGPT manual (no API). Copy the displayed complete prompt or download chatgpt-prompt.txt and upload it into ChatGPT. The complete assignment JSON is also available. No API call is made in manual mode.
8. Ask ChatGPT to research accessible primary sources and independent reporting, verify dates and claims, distinguish evidence from allegations and return the specified JSON. If research is insufficient, hold the story rather than invent facts.
9. Review the returned sources and narration. Copy the JSON object only (without Markdown fences). Keep the original topic selected and paste into Paste completed editorial JSON. Click Validate and save editorial draft.
10. Review the imported title and script. Download narration as script.txt. Open Content Library to export previous packages.
11. Verify all claims and source URLs, check attribution and rights, and obtain human editorial approval before production or publication.

## Local library
Drafts are stored in $HOME/.spectra/editorial-library, outside the repository. Open with:
```powershell
explorer "$HOME\.spectra\editorial-library"
```
Packages contain topic, title, script, description, keywords, sources, limitations and UNVERIFIED_DRAFT status. Back up this folder separately. Structural validation does not verify facts or enforce a publication hold.

## Production Studio — DIRECTOR
- Add backgrounds in Brand Studio.
- Open Production Studio, select a locally installed studio and upload/save the official logo.
- Add your approved headline, host name or attribution, optional static ticker and accurate broadcast indicator.
- Export the transparent 1080p PNG for layering over the host, or the flattened studio still for review. The screen is a still preview, not a live feed.
- See [Production Studio guide](production-studio.md) for the full workflow. Logo and studio files stay under $HOME/.spectra/brand-assets and are not committed to GitHub.

## Presentation and production extensions
- **Teleprompter Studio**: load or paste a reviewed script, choose pace and text size, rehearse or export a standalone local HTML prompter.
- **Thumbnail Designer**: select a studio or licensed photo, write a concise title, choose a TTP style and export a 1280 × 720 PNG.
- **Production Studio**: save and apply named layout presets. Confirm LIVE/BREAKING NEWS each time. Switch to Motion graphics to preview an animated logo entrance, lower third and ticker; export a transparent HTML browser source.
- See [Presentation and production tools](presentation-studio.md). No new API or online service is needed.

## Intro & Outro Studio
Create a reusable 3–10 second branded opening or closing sequence, using the original logo and a TTP brand treatment. Select Render Full HD MP4, review the resulting video and download it for your editor or OBS. Output is silent H.264 video at 1920 × 1080 and 30 fps. Install updated requirements for local FFmpeg encoding. See [Intro & Outro Studio](sequence-studio.md).

## Maintenance
Stop Streamlit with Ctrl+C. From the repository directory:
```powershell
git pull --ff-only origin main
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m streamlit run dashboard.py --server.address 127.0.0.1
```
Sprint 12 expects 64 tests; check final OK before restarting. Install updated requirements before running the suite; Sprint 12 adds imageio-ffmpeg for local MP4 encoding. Do not overwrite local changes to resolve conflicts blindly.

## Troubleshooting
- Browser unavailable: check PowerShell and localhost:8501.
- No stories: select feeds, acknowledge terms and refresh.
- Irrelevant headlines: disable unclassified headlines and adjust categories.
- Feed failure: check Source health and select alternatives.
- API key requested: switch to ChatGPT manual mode. Optional API mode is separately billed.
- JSON error: paste only the complete object; ensure required fields and source references.
- Topic mismatch: select the original assignment topic.
- Missing drafts: check local library folder; it is not synced to GitHub.

## Scope and limitations
Live RSS discovery and ranking are operational prototypes. Research ledger, manual bridge and local library are prototype features. Brand Studio and DIRECTOR provide locally installed studio backgrounds and static and browser-based motion graphics. Teleprompter, thumbnail design and local broadcast presets are available. Automated article retrieval and factual verification, voice-over, full-story video assembly and automatic publishing are not implemented. Intro & Outro Studio renders short, silent MP4 motion sequences locally. See [TTP brand identity](ttp-brand-identity.md). Never treat imported drafts as approved reporting.
