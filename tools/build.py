"""Builds _site/: copies the site and writes photos.json + 640px thumbnails for photos in the photos/ folder.
Google Drive photos are NOT copied - the browser fetches them live (see content.json "drive").
Local:  pip install pillow && python tools/build.py && cd _site && python -m http.server"""
import json, re, shutil, sys
from pathlib import Path
from urllib.parse import quote
from PIL import Image, ImageOps
ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "_site"
EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
nat = lambda s: [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", str(s))]
shutil.rmtree(OUT, ignore_errors=True); (OUT / "thumbs").mkdir(parents=True)
for f in ("index.html", "content.json"): shutil.copy(ROOT / f, OUT / f)
items = []
for p in sorted((q for q in (ROOT / "photos").rglob("*") if q.suffix.lower() in EXT), key=lambda q: nat(q.as_posix())):
    rel = p.relative_to(ROOT).as_posix(); dst = OUT / rel; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy(p, dst)
    if dst.stat().st_size > 100 * 1024 * 1024: print("WARNING: over 100 MB (GitHub limit):", rel)
    th = "thumbs/" + rel[7:].replace("/", "__") + ".jpg"
    try:
        t = ImageOps.exif_transpose(Image.open(p)).convert("RGB"); t.thumbnail((640, 640)); t.save(OUT / th, "JPEG", quality=78)
    except Exception as e: print("thumb failed", rel, e); th = rel
    items.append({"src": quote(rel), "thumb": quote(th)})
(OUT / "photos.json").write_text(json.dumps(items))
size = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
print(f"{len(itsems)} photos, site {size/1e6:.0f} MB (Pages limit 1 GB)")
if size > 1_000_000_000: sys.exit("Site exceeds 1 GB - resize or remove photos")
