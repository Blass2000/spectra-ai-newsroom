# SPECTRA — Presentation and production tools (Sprint 11)

These are deterministic local tools for the Tell The People Media workflow, not autonomous publication agents. They require no new credentials, services or dependencies beyond the existing SPECTRA installation.

## 1. Teleprompter Studio

- Select a saved editorial draft or paste a narration script. Saved drafts remain unverified; verify facts and sources before using one.
- Review the text, select starting words per minute (145 is the default), font size, and optional mirror mode.
- Acknowledge reviewing the script for rehearsal. Use Start, Pause, Restart, pace and font controls. Scroll manually while paused; use Space when focus is not on another control. Pace is an estimate based on word count.
- Download the standalone HTML file and open it locally in a browser on Sunny's presentation screen. Mirror flips only narration, not controls. The file contains your script; do not post it publicly or share it unintentionally.

## 2. Thumbnail Designer

- Enter a short, accurate headline (up to 110 characters) and optional program label.
- Choose Signature blue, Breaking red, or Light editorial. Select an installed studio or upload a suitable still photo you own or have rights to use.
- Optional: include the original, locally saved logo. Turn it off if the background already contains branding.
- Preview and download the 1280 × 720 PNG. A solid text panel covers the left part of the photo, preserving the right side. Use a photo with the subject on the right. Shorten text if it does not fit.
- Check the thumbnail at small size and make sure it accurately represents the video. SPECTRA does not upload to YouTube.

## 3. Broadcast presets

In Production Studio, set a background, headline, byline, indicator, ticker and logo setting. Expand **Save current layout**, enter a name, and save it. Expand **Broadcast presets** to apply a saved setup. A duplicate name requires explicit overwrite. It stores no approval; LIVE and BREAKING NEWS require reconfirmation after loading or changing layout/copy.

Presets are saved to `~/.spectra/brand-assets/broadcast-presets.json`, outside GitHub. Back up this folder with other local assets. Copy is retained in presets and should be reviewed before reuse on new stories.

## 4. Motion graphics

In Production Studio, select **Motion graphics** instead of **Static still**. The logo, when enabled and available, enters once; the lower third slides in once; the headline crawl repeats at the selected speed. There are no flashes or voice synthesis. Review the preview, then export a self-contained transparent HTML browser overlay.

- Open the HTML in a compatible browser for review. For a live show, add it as a local browser source in your broadcast application at 1920 × 1080. Keep the exported file on your computer. Position the browser source above your camera; place the studio background below the camera.
- Refresh the browser source to replay the entrance. The preview uses the selected studio image, but the export contains only the overlay.
- The motion export is HTML, not a video file. The motion overlay itself has no MP4, alpha-channel video, audio, livestream, or recording integration. For short full-frame opening/closing MP4s, use [Intro & Outro Studio](sequence-studio.md). Check playback and transparency in your actual broadcast software before a show.

## Verification

The Python test suite checks layout validation, logo preservation, local preset round trips, safe treatment of HTML text, motion markup, dimensions and editorial review boundaries. Complete operator acceptance on the actual Windows PC, browser, and broadcast application before relying on these features live.
