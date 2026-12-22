"""Streamlit views for narration and YouTube thumbnail preparation."""
import json
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image
from agents.identity import STUDIOS, studio_path
from agents.director import load_image, logo_path, png_bytes
from agents.teleprompter import MAX_SCRIPT, script_stats, teleprompter_html
from agents.thumbnail import STYLES, compose_thumbnail


def _drafts():
    drafts = {}
    folder = Path.home() / ".spectra" / "editorial-library"
    for path in sorted(folder.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data.get("title"), str) and isinstance(data.get("script"), str):
                drafts[path.name] = data
        except (OSError, ValueError, AttributeError):
            continue
    return drafts


def show_teleprompter():
    st.header("Teleprompter Studio")
    st.caption("Sunny's presentation desk · Rehearse local scripts or open a standalone prompter on a second screen.")
    drafts = _drafts()
    if drafts:
        choice = st.selectbox("Load a saved editorial draft", list(drafts),
                              format_func=lambda key: drafts[key]["title"]+" · "+key[:8])
        if st.button("Load selected script"):
            if len(drafts[choice]["script"]) > MAX_SCRIPT:
                st.error("The saved script exceeds 20,000 characters. Shorten it before loading.")
            else:
                st.session_state["tpScript"] = drafts[choice]["script"]
                st.session_state["tpReviewed"] = False
        st.caption("Saved drafts are unverified. Loading does not approve them.")
    def reset_review():
        st.session_state["tpReviewed"] = False
    script = st.text_area("Narration script", height=230, max_chars=MAX_SCRIPT, key="tpScript", on_change=reset_review)
    a,b,c = st.columns(3)
    pace = a.slider("Starting pace (words/minute)", 60, 260, 145)
    font = b.slider("Starting font size", 24, 90, 48)
    mirror = c.checkbox("Mirror text", value=False)
    if not script.strip():
        st.info("Load an editorial draft or paste narration.")
        return
    try:
        words, seconds = script_stats(script, pace)
        st.caption(f"{words} words · estimated {seconds//60} min {seconds%60} sec at {pace} words/min")
        if not st.checkbox("I have reviewed this script and authorize it for rehearsal", key="tpReviewed"):
            return
        html = teleprompter_html(script, pace, font, mirror)
        components.html(html, height=540, scrolling=False)
        st.download_button("Download standalone teleprompter (.html)", html,
                           "ttp-teleprompter.html", mime="text/html")
        st.caption("Open the downloaded file in your browser. Start, pause, restart, adjust pace and font, or mirror for a reflective prompter. It runs locally without a network connection.")
    except ValueError as exc:
        st.error(str(exc))


def show_thumbnail():
    st.header("Thumbnail Designer")
    st.caption("1280 × 720 · Create a branded still from an approved headline and your own imagery.")
    controls, preview = st.columns([1,2])
    with controls:
        headline = st.text_area("Thumbnail headline", max_chars=110, height=100)
        label = st.text_input("Program label", "TELL THE PEOPLE MEDIA", max_chars=32)
        style = st.selectbox("Visual style", STYLES)
        installed = [name for name in STUDIOS if studio_path(name).is_file()]
        studio = st.selectbox("Studio background", ["Solid brand color"]+installed)
        upload = st.file_uploader("Optional photo or original background", type=["png","jpg","jpeg","webp"], key="thumbPhoto")
        use_logo = st.checkbox("Include saved TTP logo", value=False, disabled=not logo_path().is_file())
        st.caption("Use a photo you own or are licensed to use. The right side stays visible; avoid artwork with important details on the left.")
    with preview:
        if not headline.strip():
            st.info("Enter a concise, reviewed headline to preview the thumbnail.")
            return
        try:
            background = load_image(upload.getvalue()) if upload else (
                load_image(studio_path(studio).read_bytes()) if studio in installed else None)
            logo = load_image(logo_path().read_bytes()) if use_logo else None
            image = compose_thumbnail(headline, background, logo, style, label)
            st.image(image, caption="YouTube landscape thumbnail", width="stretch")
            st.download_button("Export 1280 × 720 PNG", png_bytes(image), "ttp-thumbnail.png", mime="image/png")
            st.caption("Review the final crop and headline for accuracy before uploading to YouTube. Nothing is uploaded automatically.")
        except (OSError, ValueError, Image.DecompressionBombError) as exc:
            st.error(str(exc))
