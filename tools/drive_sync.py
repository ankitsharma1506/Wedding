"""Downloads every image in a Google Drive folder (recursively) into a cache dir.
Auth: GDRIVE_SA_JSON (service account key JSON, folder shared with its email)  OR  GDRIVE_API_KEY (folder shared 'anyone with link').
Folder: GDRIVE_FOLDER_ID. Raises on any failure so a bad sync never replaces the live site with one missing photos."""
import json, os, re
from pathlib import Path
import requests
API = "https://www.googleapis.com/drive/v3"
MIME = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp", "image/gif": ".gif"}
safe = lambda s: re.sub(r"[^\w\-. ()]", "_", s).strip() or "unnamed"

def _session():
    s, params = requests.Session(), {}
    if os.environ.get("GDRIVE_SA_JSON"):
        from google.oauth2 import service_account
        from google.auth.transport.requests import Request
        c = service_account.Credentials.from_service_account_info(
            json.loads(os.environ["GDRIVE_SA_JSON"]), scopes=["https://www.googleapis.com/auth/drive.readonly"])
        c.refresh(Request()); s.headers["Authorization"] = "Bearer " + c.token
    elif os.environ.get("GDRIVE_API_KEY"):
        params["key"] = os.environ["GDRIVE_API_KEY"]
    else:
        raise SystemExit("Drive sync: set GDRIVE_SA_JSON or GDRIVE_API_KEY")
    return s, params

def sync(cache: Path):
    cache.mkdir(exist_ok=True)
    s, base = _session(); queue = [(os.environ["GDRIVE_FOLDER_ID"].strip(), "")]
    out, seen, keep = [], set(), set()
    while queue:
        fid, prefix = queue.pop(0); tok = None
        while True:
            q = {**base, "q": f"'{fid}' in parents and trashed=false", "pageSize": 1000, "supportsAllDrives": "true",
                 "includeItemsFromAllDrives": "true", "fields": "nextPageToken,files(id,name,mimeType,md5Checksum)"}
            if tok: q["pageToken"] = tok
            r = s.get(f"{API}/files", params=q, timeout=60); r.raise_for_status(); d = r.json()
            for f in d.get("files", []):
                if f["mimeType"] == "application/vnd.google-apps.folder":
                    queue.append((f["id"], prefix + safe(f["name"]) + "/")); continue
                if f["mimeType"] not in MIME: continue
                local = cache / f"{f['id']}_{f.get('md5Checksum', 'x')}{MIME[f['mimeType']]}"; keep.add(local.name)
                if not local.exists():
                    with s.get(f"{API}/files/{f['id']}", params={**base, "alt": "media", "supportsAllDrives": "true"}, stream=True, timeout=120) as g:
                        g.raise_for_status(); tmp = local.with_suffix(".part")
                        with open(tmp, "wb") as fh:
                            for chunk in g.iter_content(1 << 20): fh.write(chunk)
                        tmp.rename(local)
                name = prefix + safe(f["name"])
                if name.lower() in seen: name = re.sub(r"(\.\w+)?$", f"-{f['id'][:6]}\\1", name, count=1)
                seen.add(name.lower()); out.append((name, local))
            tok = d.get("nextPageToken")
            if not tok: break
    for old in cache.iterdir():
        if old.name not in keep: old.unlink()
    print(f"Drive: {len(out)} images")
    return out
