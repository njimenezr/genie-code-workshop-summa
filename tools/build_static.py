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
