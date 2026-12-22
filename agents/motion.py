"""Self-contained transparent HTML browser-source graphics, no network."""
from base64 import b64encode
from html import escape
from PIL import Image
from agents.director import SIZE, STATUSES, compose_overlay, png_bytes


def _uri(image):
    return "data:image/png;base64," + b64encode(png_bytes(image)).decode("ascii")


def _layer(image, css_class, bounds=None):
    bounds = bounds or image.getbbox()
    if bounds is None:
        return ""
    x, y, right, bottom = bounds
    return (f'<img alt="" class="layer {css_class}" style="left:{x}px;top:{y}px;'
            f'width:{right-x}px;height:{bottom-y}px" src="{_uri(image.crop(bounds))}">')


def motion_html(headline="", byline="", ticker="", status="None", logo=None, speed=100, background=None):
    if type(speed) is not int or not 40 <= speed <= 180:
        raise ValueError("Ticker speed must be 40–180 pixels per second.")
    if not isinstance(ticker, str) or len(ticker) > 180:
        raise ValueError("Ticker must be at most 180 characters.")
    ticker = " ".join(ticker.split())
    # Use the same director layout and rendering as the static composition.
    lower = compose_overlay(headline, byline, " " if not ticker else "Ticker")
    if ticker:
        lower = _layer(lower, "lower", (64, 750, 1856, 935)) if headline.strip() or byline.strip() else ""
    else:
        lower = _layer(lower, "lower")
    status_layer = _layer(compose_overlay(status=status), "status")
    logo_layer = _layer(compose_overlay(logo=logo), "logo")
    banner = (f'<div class="ticker"><span class="ticker-label">HEADLINES</span>'
              f'<div class="track"><span id="crawl">{escape(ticker)}</span></div></div>') if ticker else ""
    if background is not None:
        if background.size != SIZE:
            raise ValueError("Motion preview background must be 1920 × 1080.")
        bg = '<img alt="" class="background" src="' + _uri(background.convert("RGB").resize((960, 540), Image.Resampling.LANCZOS)) + '">'
    else:
        bg = ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TTP Motion Graphics</title>
<style>
*{{box-sizing:border-box}}html,body{{width:100%;height:100%;margin:0;overflow:hidden;background:transparent}}
#stage{{width:1920px;height:1080px;position:absolute;top:50%;left:50%;transform-origin:center;overflow:hidden;font-family:Arial,sans-serif}}
.background{{position:absolute;inset:0;width:100%;height:100%}}
.layer{{position:absolute;pointer-events:none}}.logo{{animation:logo-in 1.4s cubic-bezier(.2,.7,.2,1) both}}.lower{{animation:lower-in .8s ease-out .15s both}}
@keyframes logo-in{{from{{transform:translateX(240px);opacity:0}}to{{transform:translateX(0);opacity:1}}}}
@keyframes lower-in{{from{{transform:translateY(260px);opacity:0}}to{{transform:translateY(0);opacity:1}}}}
.ticker{{position:absolute;left:64px;top:952px;width:1792px;height:64px;background:#07182f;color:white;display:flex;align-items:center;overflow:hidden}}
.ticker-label{{width:190px;height:64px;background:#004bad;font-weight:bold;font-size:27px;display:grid;place-items:center;flex:none}}
.track{{position:relative;overflow:hidden;flex:1;height:64px;display:flex;align-items:center;white-space:nowrap}}
#crawl{{font-size:34px;position:absolute;white-space:nowrap;animation:crawl linear infinite;animation-play-state:paused}}
@keyframes crawl{{from{{transform:translateX(1602px)}}to{{transform:translateX(-100%)}}}}
</style></head><body><main id="stage">{bg}{status_layer}{logo_layer}{lower}{banner}</main>
<script>
"use strict";
const stage=document.getElementById("stage");
function resize(){{const scale=Math.min(window.innerWidth/1920,window.innerHeight/1080);stage.style.transform="translate(-50%,-50%) scale("+scale+")";}}
window.addEventListener("resize",resize);resize();
const crawl=document.getElementById("crawl");
if(crawl){{crawl.style.animationDuration=((1602+crawl.getBoundingClientRect().width/(Math.min(window.innerWidth/1920,window.innerHeight/1080)||1))/{speed})+"s";crawl.style.animationPlayState="running";}}
</script></body></html>"""
