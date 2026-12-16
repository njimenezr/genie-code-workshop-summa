"""Construye index.html (guía estática, sin servidor) desde data/tracks.json y tools/template_static.html.

Uso:  python3 tools/build_static.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMAGES = {"arranque": "img/databricks-symbol.svg", "ingenieria": "img/track-engineering.svg",
          "analitica-bi": "img/track-bi.svg", "ciencia-datos": "img/track-datascience.svg",
          "gobierno-calidad": "img/track-governance.svg"}

html = (ROOT / "tools" / "template_static.html").read_text(encoding="utf-8")
tracks = json.loads((ROOT / "data" / "tracks.json").read_text(encoding="utf-8"))
colors = {t["id"]: t["color"] for t in tracks["tracks"]}

for marker, value in [("/*__TRACKS_DATA__*/{\"tracks\": []}", tracks), ("/*__COLORS__*/{}", colors),
                      ("/*__TRACK_IMAGES__*/{}", IMAGES)]:
    assert marker in html, f"falta el marcador {marker}"
    html = html.replace(marker, json.dumps(value, ensure_ascii=False))

(ROOT / "index.html").write_text(html, encoding="utf-8")
print(f"OK {ROOT / 'index.html'} ({len(html):,} bytes)")

# --- Versión offline: un solo archivo, sin dependencias de red -----------------
import base64
import re

offline = re.sub(r'\s*<link href="https://fonts\.googleapis\.com[^>]*>', "", html)
for svg in sorted((ROOT / "img").glob("*.svg")):
    uri = "data:image/svg+xml;base64," + base64.b64encode(svg.read_bytes()).decode()
    offline = offline.replace(f"img/{svg.name}", uri)
assert "img/" not in re.sub(r"data:image[^\"']*", "", offline), "quedó una imagen sin embeber"
assert "fonts.googleapis" not in offline
out = ROOT / "guia_offline" / "guia_workshop_summa.html"
out.parent.mkdir(exist_ok=True)
out.write_text(offline, encoding="utf-8")
print(f"OK {out} ({len(offline):,} bytes)")
