# Ankit's Wedding Memoir - GitHub Pages site

Landing-page memoir + auto slideshow + gallery. Drop photos into `photos/`, push, done.

## One-time setup
1. Create a GitHub repo (e.g. `ankit-wedding`), upload everything in this folder (keep `.github/` and `tools/`).
2. **Settings -> Pages -> Build and deployment -> Source: GitHub Actions.**
3. Push to `main`. The workflow builds the site; the URL appears under Settings -> Pages
   (https://YOUR-USERNAME.github.io/ankit-wedding/).

## Everyday use
- **Add photos:** repo -> `photos/` -> Add file -> Upload files (JPG, PNG, WebP, GIF). Subfolders are fine.
  Order = filename order (`01-haldi.jpg`, `02-haldi.jpg`, ... sorts naturally). The site rebuilds in ~1 minute,
  generating `photos.json` and small thumbnails automatically.
- **Edit the memoir:** open `content.json` -> bride's name, date, venue, story paragraphs, celebrations, closing note.
  Set `"hero"` to a photo path (e.g. `"photos/01-hero.jpg"`) or leave it empty to use the first photo.

## Limits and privacy
- The published site must stay under **1 GB** and each file under **100 MB**. Resize first (about 2000 px on the long edge,
  roughly 300-600 KB each) with Squoosh.app, IrfanView batch convert, or `mogrify -resize 2000x2000\> -quality 82 *.jpg`.
  That fits 1,500+ photos. Keep the full-size originals on your own storage.
- **GitHub Pages sites are public.** Anyone with the link can view them, so only add photos you are happy to share.
  Strip location data from photos (EXIF GPS) before uploading. HEIC is not supported - export as JPG.

## Preview locally
    pip install pillow
    python tools/build.py && cd _site && python -m http.server 8000     # open http://localhost:8000

## Google Drive photos (loaded live in the browser - nothing is copied to GitHub)
1. In Google Drive, set each photo folder to **Share -> General access -> Anyone with the link -> Viewer** (subfolders are included).
2. Google Cloud Console -> your project -> APIs & Services -> Credentials -> **Create credentials -> API key**. Edit the key:
   *Application restrictions* = Websites, add `https://YOUR-USERNAME.github.io/*` (and `http://localhost:8000/*` for local tests);
   *API restrictions* = Restrict key -> **Google Drive API**. (Drive API must be enabled; the service account is no longer needed.)
3. In `content.json` fill in:  `"drive": { "apiKey": "AIza...", "folders": ["FOLDER_ID_1", "FOLDER_ID_2"] }`
   (Folder ID = last part of `drive.google.com/drive/folders/<ID>`.) Commit - done. New Drive photos show up on the next page load.
The API key is visible in the page source; the referrer + API restrictions are what protect it. Drive photos appear after the `photos/` ones.
