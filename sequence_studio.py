"""Streamlit view for local opening and closing video clips."""
from hashlib import sha256
import streamlit as st
from PIL import Image
from agents.director import load_image, logo_path
from agents.identity import STUDIOS, studio_path
from agents.sequences import Sequence, SequenceRenderer, STYLES, KINDS, find_ffmpeg, render_mp4


def show_sequence_studio():
    st.header("Intro & Outro Studio")
    st.caption("Tell The People Media · Original Full HD opening and closing motion graphics")
    controls, preview = st.columns([1, 2])
    with controls:
        kind = st.radio("Sequence", KINDS, horizontal=True)
        title = st.text_input("Main title",
                              "BEYOND THE HEADLINES" if kind == "Intro" else "THANK YOU FOR WATCHING",
                              max_chars=80, key="seqTitle"+kind)
        subtitle = st.text_input("Subtitle / call to action",
                                 "News • Analysis • Perspectives" if kind == "Intro" else "Subscribe • @TellThePeopleMedia",
                                 max_chars=100, key="seqSubtitle"+kind)
        style = st.selectbox("Brand treatment", STYLES, key="seqStyle"+kind)
        seconds = st.slider("Duration (seconds)", 3, 10, 5 if kind == "Intro" else 7, key="seqSeconds"+kind)
        installed = [name for name in STUDIOS if studio_path(name).is_file()]
        background_name = st.selectbox("Background", ["Original brand motion"]+installed, key="seqBackground"+kind)
        upload = st.file_uploader("Optional original logo (PNG, JPEG or WebP)", type=["png","jpg","jpeg","webp"], key="seqLogoUpload")
        use_saved = st.checkbox("Use locally saved TTP logo", value=logo_path().is_file(), disabled=not logo_path().is_file())
        st.caption("Upload overrides saved logo for this clip only. The source artwork is not changed.")
        st.caption("The exported MP4 is silent. Add music you own or have rights to use in OBS or your video editor.")
    with preview:
        try:
            logo_data = upload.getvalue() if upload else (logo_path().read_bytes() if use_saved and logo_path().is_file() else b"")
            bg_data = studio_path(background_name).read_bytes() if background_name in installed else b""
            spec = Sequence(kind, title, subtitle, style, seconds)
            logo = load_image(logo_data) if logo_data else None
            background = load_image(bg_data) if bg_data else None
            renderer = SequenceRenderer(spec, logo, background)
            st.subheader("Design preview")
            st.image(renderer.frame(1.65).resize((960,540), Image.Resampling.LANCZOS), width="stretch",
                     caption=f"{kind} · 1920 × 1080 · 30 fps · {seconds} seconds")
            if not logo_data:
                st.caption("No separate logo selected. Add your official logo for a branded fly-in.")
            fingerprint = (spec, sha256(logo_data).hexdigest(), sha256(bg_data).hexdigest())
            result = st.session_state.get("sequenceResult")
            if result and result[0] != fingerprint:
                st.session_state.pop("sequenceResult", None)
            ffmpeg = find_ffmpeg()
            if not ffmpeg:
                st.warning("MP4 encoding needs FFmpeg. Install imageio-ffmpeg in your existing SPECTRA virtual environment, then restart.")
            if st.button("Render Full HD MP4", disabled=not ffmpeg, type="primary"):
                bar = st.progress(0.0, text="Rendering locally…")
                try:
                    data = render_mp4(renderer, ffmpeg, lambda value: bar.progress(value, text="Rendering locally…"))
                    st.session_state["sequenceResult"] = (fingerprint, data)
                    bar.empty()
                    st.success("Video rendered. Review playback below.")
                except (RuntimeError, OSError) as exc:
                    bar.empty()
                    st.error(str(exc))
            result = st.session_state.get("sequenceResult")
            if result and result[0] == fingerprint:
                st.video(result[1], format="video/mp4")
                st.download_button(f"Download {kind.lower()} MP4", result[1],
                                   f"ttp-{kind.lower()}.mp4", mime="video/mp4")
                st.caption("Import the MP4 as a media clip in your editor or as a local media source in your broadcast software.")
        except (OSError, ValueError, RuntimeError, Image.DecompressionBombError) as exc:
            st.error(str(exc))
