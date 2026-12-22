"""Streamlit view for the local DIRECTOR workspace."""
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image
from agents.identity import STUDIOS, studio_path
from agents.director import (
    SIZE, STATUSES, compose_overlay, compose_frame, load_image,
    logo_path, png_bytes, save_logo,
)
from agents.presets import presets_path, read_presets, save_preset
from agents.motion import motion_html


def _reset_confirmation():
    st.session_state["dirConfirmed"] = False


def show_production_studio():
    st.header("DIRECTOR | Production Studio")
    st.caption("Tell The People Media · Broadcast graphics · 1920 × 1080")
    st.info("Create a separate transparent layer for your host, a still preview, or an animated browser source. No streaming, recording or publishing occurs here.")
    if st.session_state.pop("dirPresetSaved", False):
        st.success("Broadcast preset saved locally.")
    installed = [name for name in STUDIOS if studio_path(name).is_file()]
    path = logo_path()
    controls, preview = st.columns([1, 2])
    with controls:
        with st.expander("Broadcast presets"):
            preset_path = presets_path()
            try:
                presets = read_presets(preset_path)
                if presets:
                    choice = st.selectbox("Saved preset", sorted(presets))
                    if st.button("Apply preset"):
                        data = presets[choice]
                        if data["studio"] not in installed:
                            st.error("Install this preset's background in Brand Studio first.")
                        else:
                            for field, key in (("studio","dirStudio"), ("headline","dirHeadline"),
                                               ("byline","dirByline"), ("status","dirStatus"),
                                               ("ticker","dirTicker"), ("show_logo","dirLogo")):
                                st.session_state[key] = data[field]
                            _reset_confirmation()
                            st.success("Preset loaded. Review its copy and indicator before use.")
            except (OSError, ValueError, TypeError) as exc:
                st.error("Preset library: "+str(exc))
            st.caption("A preset saves layout and copy, not editorial approval.")
        name = st.selectbox("Virtual studio", installed or ["No installed studio"], key="dirStudio", on_change=_reset_confirmation)
        if not installed:
            st.caption("Install a background in Brand Studio first. Overlay export still works.")
        headline = st.text_input("Lower-third headline", max_chars=140, key="dirHeadline", on_change=_reset_confirmation)
        byline = st.text_input("Host name / role or source attribution", max_chars=100, key="dirByline", on_change=_reset_confirmation)
        status = st.selectbox("Broadcast indicator", STATUSES, key="dirStatus", on_change=_reset_confirmation)
        ticker = st.text_input("Headline ticker", max_chars=180, key="dirTicker", on_change=_reset_confirmation)
        if status in ("LIVE", "BREAKING NEWS"):
            confirmed = st.checkbox("I confirm this label is accurate for the intended broadcast.", key="dirConfirmed")
        else:
            confirmed = True
        st.subheader("Official TTP logo")
        upload = st.file_uploader("Upload original PNG, JPG or WebP", type=["png", "jpg", "jpeg", "webp"])
        if upload is not None and st.button("Replace saved logo" if path.exists() else "Save original logo locally"):
            try:
                save_logo(upload.getvalue(), path)
                st.success("Original logo saved unchanged.")
            except (OSError, ValueError, Image.DecompressionBombError) as exc:
                st.error(str(exc))
        use_logo = st.checkbox("Show saved logo", value=False, disabled=not path.is_file(), key="dirLogo") and path.is_file()
        st.caption("Turn off the extra logo if the chosen background already includes TTP branding.")
        with st.expander("Save current layout"):
            preset_name = st.text_input("Preset name", max_chars=60)
            overwrite = st.checkbox("Replace existing preset with the same name")
            if st.button("Save broadcast preset", disabled=not installed):
                try:
                    save_preset(presets_path(), preset_name,
                                {"studio":name,"headline":headline,"byline":byline,"status":status,
                                 "ticker":ticker,"show_logo":use_logo}, overwrite=overwrite)
                    st.session_state["dirPresetSaved"] = True
                    st.rerun()
                except (OSError, ValueError, TypeError) as exc:
                    st.error(str(exc))
    with preview:
        st.subheader("Broadcast preview")
        mode = st.radio("Graphics mode", ["Static still", "Motion graphics"], horizontal=True)
        if not confirmed:
            st.warning("Confirm the LIVE or BREAKING NEWS label before generating graphics.")
            return
        try:
            logo = load_image(path.read_bytes()) if use_logo else None
            background = load_image(studio_path(name).read_bytes()) if installed else None
            if mode == "Motion graphics":
                speed = st.slider("Ticker speed (pixels per second)", 40, 180, 100, 10)
                placeholder = background if background is not None else Image.new("RGB", SIZE, "#526174")
                st.caption("Live preview only · the exported browser source has no background.")
                components.html(motion_html(headline, byline, ticker, status, logo, speed, placeholder),
                                height=480, scrolling=False)
                output = motion_html(headline, byline, ticker, status, logo, speed)
                st.download_button("Export animated browser overlay (.html)", output,
                                   "ttp-motion-overlay.html", mime="text/html")
                st.caption("Use a local browser source in your broadcast software at 1920 × 1080. Refresh the source to replay the logo entrance and lower third. The ticker repeats. This is not an MP4.")
            else:
                overlay = compose_overlay(headline, byline, ticker, status, logo)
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
            st.caption("Layer the background behind the camera and the transparent graphics above it. Review readability, source attribution and editorial accuracy before use.")
        except (OSError, ValueError, Image.DecompressionBombError) as exc:
            st.error(str(exc))
