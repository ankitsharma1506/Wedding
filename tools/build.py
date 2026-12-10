"""Builds _site/: copies the site, makes photos.json and 640px thumbnails.
Run locally:  pip install pillow && python tools/build.py && cd _site && python -m http.server"""
import json, re, shutil
from pathlib import Path
from PIL import Image, ImageOps
ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "_site"
EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
nat = lambda p: [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", str(p))]
shutil.rmtree(OUT, ignore_errors=True); (OUT / "thumbs").mkdir(parents=True)
for f in ("index.html", "content.json"): shutil.copy(ROOT / f, OUT / f)
files = sorted((p for p in (ROOT / "photos").rglob("*") if p.suffix.lower() in EXT), key=nat)
items, total = [], 0
for p in files:
    rel = p.relative_to(ROOT).as_posix(); size = p.stat().st_size; total += size
    if size > 100 * 1024 * 1024: print("WARNING: over 100 MB (GitHub limit):", rel)
    (OUT / rel).parent.mkdir(parents=True, exist_ok=True); shutil.copy(p, OUT / rel)
    th = "thumbs/" + rel[7:].replace("/", "__") + ".jpg"
    try:
        im = ImageOps.exif_transpose(Image.open(p)).convert("RGB"); im.thumbnail((640, 640))
        im.save(OUT / th, "JPEG", quality=78)
    except Exception as e:
        print("thumb failed", rel, e); th = rel
    items.append({"src": rel, "thumb": th})
(OUT / "photos.json").write_text(json.dumps(items))
print(f"{len(items)} photos, {total/1e6:.0f} MB (Pages site limit is 1 GB)")
