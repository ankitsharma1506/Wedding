"""Builds _site/: copies the site, merges photos from photos/ AND (optionally) a Google Drive folder,
writes photos.json and 640px thumbnails.
Local:  pip install pillow requests google-auth && python tools/build.py && cd _site && python -m http.server
Drive photos are re-encoded to max DRIVE_MAX_PX (default 2000) so phone originals fit under the 1 GB Pages limit."""
import json, os, re, shutil, sys
from pathlib import Path
from urllib.parse import quote
from PIL import Image, ImageOps
ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "_site"
EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif"}; MAXPX = int(os.environ.get("DRIVE_MAX_PX", "2000"))
nat = lambda s: [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", str(s))]
shutil.rmtree(OUT, ignore_errors=True); (OUT / "thumbs").mkdir(parents=True)
for f in ("index.html", "content.json"): shutil.copy(ROOT / f, OUT / f)
items = []

def add(rel, src, resize):
    if resize: rel = str(Path(rel).with_suffix(".jpg")).replace("\\", "/")
    dst = OUT / rel; dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        if resize:
            im = ImageOps.exif_transpose(Image.open(src)).convert("RGB"); im.thumbnail((MAXPX, MAXPX))
            im.save(dst, "JPEG", quality=82, optimize=True)
        else: shutil.copy(src, dst)
    except Exception as e: print("skipped", rel, e); return
    if dst.stat().st_size > 100 * 1024 * 1024: print("WARNING: over 100 MB (GitHub limit):", rel)
    th = "thumbs/" + rel[7:].replace("/", "__") + ".jpg"
    try:
        t = ImageOps.exif_transpose(Image.open(dst)).convert("RGB"); t.thumbnail((640, 640)); t.save(OUT / th, "JPEG", quality=78)
    except Exception as e: print("thumb failed", rel, e); th = rel
    items.append({"src": quote(rel), "thumb": quote(th)})

for p in sorted((q for q in (ROOT / "photos").rglob("*") if q.suffix.lower() in EXT), key=lambda q: nat(q.as_posix())):
    add(p.relative_to(ROOT).as_posix(), p, False)
if os.environ.get("GDRIVE_FOLDER_ID"):
    sys.path.insert(0, str(Path(__file__).parent)); from drive_sync import sync
    for name, path in sorted(sync(ROOT / ".drive-cache"), key=lambda t: nat(t[0])):
        add("photos/drive/" + name, path, True)
(OUT / "photos.json").write_text(json.dumps(items))
size = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
print(f"{len(items)} photos, site {size/1e6:.0f} MB (Pages limit 1 GB)")
if size > 1_000_000_000: sys.exit("Site exceeds 1 GB - lower DRIVE_MAX_PX or remove photos")