"""Offline browser teleprompter with escaped, operator-reviewed narration."""
from html import escape

MAX_SCRIPT = 20_000


def script_stats(script, wpm=145):
    if not isinstance(script, str) or not script.strip() or len(script) > MAX_SCRIPT:
        raise ValueError("Enter a nonempty script of at most 20,000 characters.")
    if type(wpm) is not int or not 60 <= wpm <= 260:
        raise ValueError("Reading pace must be 60–260 words per minute.")
    words = len(script.split())
    return words, round(words * 60 / wpm)


def teleprompter_html(script, wpm=145, font_size=48, mirror=False):
    words, duration = script_stats(script, wpm)
    if type(font_size) is not int or not 24 <= font_size <= 90:
        raise ValueError("Font size must be 24–90 pixels.")
    if type(mirror) is not bool:
        raise ValueError("Mirror must be true or false.")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TTP Teleprompter</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#07182f;color:#fff;font-family:Arial,sans-serif;height:100vh;display:flex;flex-direction:column}}
header{{display:flex;flex-wrap:wrap;gap:10px;align-items:center;padding:10px 16px;background:#102744;border-bottom:2px solid #004bad}}
header strong{{margin-right:auto}}button,input{{font:inherit}}button{{background:#004bad;color:white;border:1px solid #718eb0;border-radius:6px;padding:8px 14px;cursor:pointer}}button:focus-visible,input:focus-visible{{outline:3px solid #fff}}
label{{display:flex;align-items:center;gap:5px}}input[type=range]{{width:90px}}#viewport{{position:relative;flex:1;overflow:auto;min-height:0;scrollbar-width:thin}}
#copy{{font-size:{font_size}px;line-height:1.5;white-space:pre-wrap;overflow-wrap:anywhere;max-width:1100px;margin:0 auto;padding:40vh 6vw;transform:scaleX({-1 if mirror else 1})}}
#guide{{position:relative;height:0;top:0;pointer-events:none}}footer{{padding:8px 16px;background:#102744;color:#e8edf4;display:flex;align-items:center;gap:10px}}progress{{flex:1;accent-color:#ff3130}}
</style></head>
<body><header><strong>TTP | Teleprompter</strong><button id="play" type="button">Start</button><button id="restart" type="button">Restart</button>
<label>Pace <input id="pace" type="range" min="60" max="260" value="{wpm}"><output id="paceValue">{wpm} wpm</output></label>
<label>Text <input id="font" type="range" min="24" max="90" value="{font_size}"></label>
<button id="mirror" type="button" aria-pressed="{str(mirror).lower()}">Mirror</button></header>
<main id="viewport" tabindex="0" aria-label="Narration"><div id="copy">{escape(script)}</div></main>
<footer><span id="estimate">{words} words · {duration} sec est.</span><progress id="progress" max="100" value="0"></progress><span id="position">0%</span></footer>
<script>
"use strict";
const view=document.getElementById("viewport"), copy=document.getElementById("copy"), play=document.getElementById("play"), pace=document.getElementById("pace"), font=document.getElementById("font"), mirror=document.getElementById("mirror");
const count={words}; let running=false,last=0,y=0,frame=0;
function extent(){{return Math.max(0,view.scrollHeight-view.clientHeight)}}
function progress(){{const pct=extent()?Math.round(100*view.scrollTop/extent()):0;document.getElementById("progress").value=pct;document.getElementById("position").textContent=pct+"%";}}
function pause(){{running=false;cancelAnimationFrame(frame);play.textContent="Start";}}
function toggle(){{if(running){{pause();return}}if(view.scrollTop>=extent()-1)view.scrollTop=0;y=view.scrollTop;last=0;running=true;play.textContent="Pause";frame=requestAnimationFrame(step);}}
function step(now){{if(!running)return;if(last){{y+=Math.min(now-last,100)*extent()/(Math.max(1,count*60/Number(pace.value))*1000);view.scrollTop=y;progress();}}last=now;if(y>=extent()){{pause();return}}frame=requestAnimationFrame(step);}}
play.onclick=toggle;document.getElementById("restart").onclick=()=>{{pause();view.scrollTop=0;y=0;progress();}};
pace.oninput=()=>{{document.getElementById("paceValue").textContent=pace.value+" wpm";document.getElementById("estimate").textContent=count+" words · "+Math.round(count*60/Number(pace.value))+" sec est.";}};
font.oninput=()=>{{pause();copy.style.fontSize=font.value+"px";progress();}};
mirror.onclick=()=>{{const active=mirror.getAttribute("aria-pressed")!=="true";mirror.setAttribute("aria-pressed",String(active));copy.style.transform=active?"scaleX(-1)":"scaleX(1)";}};
view.addEventListener("scroll",progress);view.addEventListener("wheel",pause,{{passive:true}});view.addEventListener("touchstart",pause,{{passive:true}});
document.addEventListener("keydown",e=>{{if(e.code==="Space"&&!["INPUT","BUTTON","TEXTAREA"].includes(document.activeElement.tagName)){{e.preventDefault();toggle();}}}});
</script></body></html>"""
