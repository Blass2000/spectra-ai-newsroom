# DIRECTOR — TTP Production Studio

DIRECTOR is a deterministic, local compositor for Full HD broadcast graphics. Static PNG export and animated HTML browser-source export are available. It is not a live-streaming or video-generation service.

## Create your first composition

1. In **Brand Studio**, confirm that your approved 16:9 studio backgrounds have been installed.
2. Open **Production Studio**. Select one of the installed studios.
3. Upload your official TTP logo (PNG, JPEG or WebP) and choose **Save original logo locally**. Enable **Show saved logo**. A replacement requires an explicit save; the original file bytes are retained intact at `~/.spectra/brand-assets/logo-master`.
4. Enter the approved headline, host name/title or source attribution and optional ticker. Select an accurate indicator, or leave it at None. LIVE and BREAKING NEWS require confirmation.
5. Inspect the preview. Shorten text if it does not fit. Download either:
   - **1080p studio still**: flattened background and graphics; not designed to be layered over a camera.
   - **Transparent 1080p broadcast overlay**: graphics only, clear in the middle for the presenter.
6. In your broadcast or editing software, put the virtual studio below the host camera and the transparent overlay above it. Camera background removal and scene setup happen in that software.
7. Review legibility, editorial verification, use rights and correct status labels before broadcasting.

## Technical notes

- Output: 1920 × 1080 PNG, RGB for the composite and RGBA for the overlay.
- Logos retain their original aspect ratio; the rendered version sits on a white tile for contrast. Transparency in the source is respected, but exterior white is not removed automatically. True SVG tracing and validated transparent logo derivatives remain future work.
- All inputs stay local; no API or new credentials are used. Back up the asset folder separately.
- In the static mode, the ticker is static. Motion mode exports a local transparent HTML browser source with a moving ticker, logo entrance and lower-third entrance. The overlay does not render MP4. Use Intro & Outro Studio for short full-frame MP4 clips. Voice-over, full-story assembly, streaming and publishing integrations are not included. See [Presentation and production tools](presentation-studio.md).
- Tests cover image decoding, dimensions, center transparency, flattening, logo preservation, failed uploads and text validation. The operator must still inspect their own artwork and broadcast layout.

See the [brand identity](ttp-brand-identity.md) and [user guide](user-guide.md).
