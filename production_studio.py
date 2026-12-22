"""Streamlit view for the local DIRECTOR workspace."""
import streamlit as st
from PIL import Image
from agents.identity import STUDIOS, studio_path
from agents.director import (
    SIZE, STATUSES, compose_overlay, compose_frame, load_image,
    logo_path, png_bytes, save_logo,
)


def show_production_studio():
    st.header("DIRECTOR | Production Studio")
    st.caption("Tell The People Media · Static broadcast graphics · 1920 × 1080")
    st.info("Create a transparent graphics layer for your host, or a still preview over an installed virtual studio. No streaming, recording, or publishing occurs here.")
    controls, preview = st.columns([1, 2])
    with controls:
        installed = [name for name in STUDIOS if studio_path(name).is_file()]
        name = st.selectbox("Virtual studio", installed or ["No installed studio"])
        if not installed:
            st.caption("Install a background in Brand Studio first. Overlay export still works.")
        headline = st.text_input("Lower-third headline", max_chars=140)
        byline = st.text_input("Host name / role or source attribution", max_chars=100)
        status = st.selectbox("Broadcast indicator", STATUSES)
        ticker = st.text_input("Static headline ticker", max_chars=180)
        if status in ("LIVE", "BREAKING NEWS"):
            confirmed = st.checkbox("I confirm this label is accurate for the intended broadcast.")
        else:
            confirmed = True
        st.subheader("Official TTP logo")
        path = logo_path()
        upload = st.file_uploader("Upload original PNG, JPG or WebP", type=["png", "jpg", "jpeg", "webp"])
        if upload is not None and st.button("Replace saved logo" if path.exists() else "Save original logo locally"):
            try:
                save_logo(upload.getvalue(), path)
                st.success("Original logo saved unchanged.")
            except (OSError, ValueError, Image.DecompressionBombError) as exc:
                st.error(str(exc))
        use_logo = st.checkbox("Show saved logo", value=path.is_file(), disabled=not path.is_file())
        st.caption("Logo master and backgrounds stay on this PC, outside GitHub. An opaque logo remains opaque; no artwork is regenerated.")
    with preview:
        st.subheader("Broadcast preview")
        if not confirmed:
            st.warning("Confirm the LIVE or BREAKING NEWS label before generating graphics.")
            return
        try:
            logo = load_image(path.read_bytes()) if use_logo else None
            overlay = compose_overlay(headline, byline, ticker, status, logo)
            background = load_image(studio_path(name).read_bytes()) if installed else None
            if background is not None:
                frame = compose_frame(background, overlay)
                st.image(frame, caption="Studio composition · host not included", width="stretch")
                st.download_button("Export 1080p studio still", png_bytes(frame),
                                   "ttp-studio-composition.png", mime="image/png")
            else:
                placeholder = Image.new("RGB", SIZE, "#526174")
                st.image(compose_frame(placeholder, overlay), caption="Overlay preview on a neutral background", width="stretch")
            st.download_button("Export transparent 1080p broadcast overlay", png_bytes(overlay),
                               "ttp-broadcast-overlay.png", mime="image/png")
            st.caption("Layer the background behind the camera and the transparent PNG above it in your broadcast editor. Review readability, source attribution and editorial accuracy before use.")
        except (OSError, ValueError, Image.DecompressionBombError) as exc:
            st.error(str(exc))
