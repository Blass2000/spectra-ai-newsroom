# Intro & Outro Studio — Sprint 12

Create reusable, silent Full HD opening and closing clips locally. This is an original brand motion template, not a recreation of an existing broadcast network's graphics.

## Install the encoder

From your existing SPECTRA virtual environment, install the updated requirements:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The new imageio-ffmpeg dependency supplies a local FFmpeg executable on supported platforms. A system FFmpeg with H.264 (libx264) support can also be used. Encoding does not make API calls. OBS being installed does not guarantee its encoder is available on the command line.

## Make a clip

1. Open **Intro & Outro Studio** in SPECTRA.
2. Choose Intro or Outro. The introductory default is "Beyond the Headlines"; the closing default is "Thank You for Watching" with the TTP YouTube handle.
3. Edit the title/subtitle, choose Signature blue, Signal red or Daylight editorial, and choose 3–10 seconds. Five seconds for an intro and seven for an outro are suggested.
4. Use the original brand-motion background or one of your installed virtual studios. An optional studio image is dimmed behind the title for readability.
5. Select your saved official logo or upload the original logo for this clip. The master stays unchanged. The logo enters on a white tile; if the background already has branding, you may omit the additional logo.
6. Inspect the steady-state design preview. Shorten text if necessary. Click **Render Full HD MP4**, wait for local encoding, and inspect the actual video playback.
7. Download the MP4. Switch sequence type to create the other clip. Changing the settings invalidates the previous rendered preview until you re-render.

## Use in production

- In an editor, place the intro before Sunny's main segment and the outro after it.
- In OBS, use a local media source for each clip, with loop disabled when you want a single playback. Manually switch to the presenter when the intro finishes. Configure and test your scenes in OBS; SPECTRA does not switch scenes or start streaming.
- The MP4 has 1920 × 1080 pixels, 30 frames per second, H.264, yuv420p, and no audio. Add your own licensed music or recorded audio in your editor/OBS. The intro holds its final title; the outro fades to broadcast navy.
- Keep both clips in your local production folder. Nothing is sent to YouTube or committed to GitHub when you render a clip.

## Testing

The Python suite includes an actual H.264 render smoke test when FFmpeg is available, alongside layout, duration, input validation, logo preservation and animation checks. Review your actual uploaded artwork and verify playback in your local editor and OBS.
