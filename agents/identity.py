"""Local TTP brand assets; no network calls."""
from pathlib import Path
STUDIOS = {
    "Signature Newsroom": "signature-newsroom",
    "Global Affairs": "global-affairs",
    "Washington Bureau": "washington-bureau",
    "Breaking News": "breaking-news",
    "Beyond the Headlines": "beyond-the-headlines",
    "Executive Interview": "executive-interview",
    "Election Command Center": "election-command",
    "Daylight Studio": "daylight-studio",
    "Business & Technology": "business-technology",
    "Culture & Entertainment": "culture-entertainment",
}
PALETTE = {"Patriot Blue":"#004BAD","Signal Red":"#FF3130","Broadcast Navy":"#07182F","Pure White":"#FFFFFF","Newsroom Gray":"#E8EDF4"}
def studio_path(name):
    return Path.home()/".spectra"/"brand-assets"/"studios"/(STUDIOS[name]+".png")
