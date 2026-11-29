"""Photo tagger: a small local app to caption and tag the photos in data/fotos.csv.

Run it with `py -3 tools/photo-tagger/app.py` (or double-click start.bat). It opens in the browser at
http://127.0.0.1:8777 and only listens on this computer. Standard library only; nothing to install.

It is a local tool: it lives in tools/, which Quarto never publishes, and it only changes data/fotos.csv
(keeping a dated backup of the previous version in tools/photo-tagger/backups/).
"""

import csv
import datetime as dt
import io
import json
import mimetypes
import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CSV_PATH = ROOT / "data" / "fotos.csv"
TAG_REF = ROOT / "data" / "photo-tag-reference.csv"
FOTOS = ROOT / "fotos"
HISTORIAS = ROOT / "historias"
BACKUPS = HERE / "backups"
COLUMNS = ["arquivo", "mes", "tags", "cortesia", "legenda_pt", "legenda_en"]
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
PORT = 8777
KEEP_BACKUPS = 30


# ---------- data ----------

def read_csv():
    """Rows of data/fotos.csv as dicts, plus the header (kept as it is in the file)."""
    text = CSV_PATH.read_text(encoding="utf-8-sig")
    rows = list(csv.reader(io.StringIO(text)))
    header = rows[0]
    return header, [dict(zip(header, r + [""] * (len(header) - len(r)))) for r in rows[1:] if any(c.strip() for c in r)]


def write_csv(header, rows):
    """Write data/fotos.csv the way it is stored now (UTF-8 with BOM, LF, minimal quoting), after a backup."""
    BACKUPS.mkdir(exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    shutil.copy2(CSV_PATH, BACKUPS / f"fotos-{stamp}.csv")
    for old in sorted(BACKUPS.glob("fotos-*.csv"))[:-KEEP_BACKUPS]:
        old.unlink()
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header)
    for r in rows:
        writer.writerow([r.get(h, "") for h in header])
    data = ("﻿" + out.getvalue()).encode("utf-8")
    # On Windows a file that was just read (editor, Excel, virus scan) can briefly refuse to open; retry.
    for attempt in range(1, 9):
        try:
            CSV_PATH.write_bytes(data)
            return
        except PermissionError:
            if attempt == 8:
                raise
            time.sleep(0.3 * attempt)
        except OSError as e:
            if attempt == 8 or getattr(e, "winerror", None) not in (32, 33, 1224):
                raise
            time.sleep(0.3 * attempt)


def image_files():
    """Every image under fotos/, as paths relative to fotos/ with forward slashes."""
    return sorted(p.relative_to(FOTOS).as_posix() for p in FOTOS.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_EXT)


def tag_reference():
    """Known area / zone / missionary tags (data/photo-tag-reference.csv, written by every site build)."""
    if not TAG_REF.exists():
        return []
    with TAG_REF.open(encoding="utf-8") as f:
        return [{"tag": r["tag"], "label": r["label"], "context": r["context"]} for r in csv.DictReader(f)]


def stories():
    out = []
    for p in sorted(HISTORIAS.glob("*.json")):
        if p.name.startswith("_"):
            continue
        try:
            j = json.loads(p.read_text(encoding="utf-8-sig"))
        except ValueError:
            continue
        langs = j.get("languages", {})
        title = (langs.get("en") or {}).get("title") or (langs.get("pt-BR") or {}).get("title") or p.stem
        out.append({"id": j.get("id") or p.stem, "title": title})
    return out


def state():
    header, rows = read_csv()
    files = image_files()
    listed = {r["arquivo"] for r in rows}
    on_disk = set(files)
    return {
        "columns": header,
        "rows": [{**{c: r.get(c, "") for c in COLUMNS}, "exists": r["arquivo"] in on_disk} for r in rows],
        "unlisted": [f for f in files if f not in listed],
        "tags": tag_reference(),
        "stories": stories(),
    }


def save_row(values):
    """Update the row for values['arquivo'] (or add it at the end). Re-reads the file first, so edits made
    elsewhere to other rows are kept."""
    arquivo = (values.get("arquivo") or "").strip()
    if not arquivo:
        raise ValueError("missing 'arquivo'")
    if not (FOTOS / arquivo).resolve().is_relative_to(FOTOS.resolve()):
        raise ValueError("file is outside fotos/")
    header, rows = read_csv()
    clean = {c: " ".join(str(values.get(c, "")).split()) for c in COLUMNS if c != "arquivo"}
    for r in rows:
        if r["arquivo"] == arquivo:
            r.update(clean)
            break
    else:
        rows.append({"arquivo": arquivo, **clean})
    write_csv(header, rows)
    return {"ok": True, "saved": arquivo}


def run_check():
    """Run the site's own data build (validates every tag and story link)."""
    node = shutil.which("node")
    if not node:
        return {"ok": False, "output": "Node.js was not found, so the site check can't run here."}
    p = subprocess.run([node, "scripts/build-conteudo.mjs"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return {"ok": p.returncode == 0, "output": (p.stdout + p.stderr).strip()}


# ---------- web server ----------

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # keep the console quiet
        pass

    def send_json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_file(self, path, ctype=None):
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype or mimetypes.guess_type(path.name)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        if url.path in ("/", "/index.html"):
            return self.send_file(HERE / "index.html", "text/html; charset=utf-8")
        if url.path == "/api/state":
            return self.send_json(state())
        if url.path.startswith("/fotos/"):
            rel = urllib.parse.unquote(url.path[len("/fotos/"):])
            target = (FOTOS / rel).resolve()
            if target.is_relative_to(FOTOS.resolve()) and target.is_file():
                return self.send_file(target)
        self.send_error(404)

    def do_POST(self):
        # Only accept requests from this app's own page.
        origin = self.headers.get("Origin")
        if origin and urllib.parse.urlparse(origin).hostname not in ("127.0.0.1", "localhost"):
            return self.send_error(403)
        length = int(self.headers.get("Content-Length") or 0)
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
            if self.path == "/api/save":
                return self.send_json(save_row(payload))
            if self.path == "/api/check":
                return self.send_json(run_check())
        except Exception as e:  # report problems to the page instead of crashing the server
            return self.send_json({"ok": False, "error": str(e)}, 400)
        self.send_error(404)


def main():
    if not CSV_PATH.exists():
        sys.exit(f"Can't find {CSV_PATH}. Run this from the o-chamado folder.")
    port = PORT
    for candidate in range(PORT, PORT + 10):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", candidate), Handler)
            port = candidate
            break
        except OSError:
            continue
    else:
        sys.exit("No free port between 8777 and 8786.")
    url = f"http://127.0.0.1:{port}/"
    print(f"Photo tagger running at {url}  (Ctrl+C to stop)")
    if "--no-browser" not in sys.argv:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
