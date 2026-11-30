"""Photo tagger: a small local app to caption and tag the photos in data/fotos.csv.

Run it with `py -3 tools/photo-tagger/app.py` (or double-click start.bat). It opens in the browser at
http://127.0.0.1:8777 and only listens on this computer. Standard library only; nothing to install.

It is a local tool: it lives in tools/, which Quarto never publishes. It changes data/fotos.csv (keeping a dated
backup of the previous version in tools/photo-tagger/backups/) and, only with the Delete button, removes a photo
from fotos/ (to the Recycle Bin on Windows).
"""

import csv
import ctypes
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
        "translate": translate_status(),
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


def pages_using(arquivo):
    """Pages that show this photo directly (the carousel, the temple photos), so it can't just be deleted."""
    needle = f"fotos/{arquivo}".lower()
    pages = [*ROOT.glob("*.qmd"), *(ROOT / "woodward").rglob("*.qmd"), ROOT / "_quarto.yml", ROOT / "theme.scss"]
    return [p.relative_to(ROOT).as_posix() for p in pages
            if p.is_file() and needle in urllib.parse.unquote(p.read_text(encoding="utf-8-sig")).lower()]


def remove_file(path):
    """Send the file to the Recycle Bin (Windows); elsewhere, delete it."""
    if sys.platform != "win32":
        path.unlink()
        return
    from ctypes import wintypes

    class SHFILEOPSTRUCTW(ctypes.Structure):
        _fields_ = [("hwnd", wintypes.HWND), ("wFunc", wintypes.UINT), ("pFrom", wintypes.LPCWSTR),
                    ("pTo", wintypes.LPCWSTR), ("fFlags", ctypes.c_ushort), ("fAnyOperationsAborted", wintypes.BOOL),
                    ("hNameMappings", ctypes.c_void_p), ("lpszProgressTitle", wintypes.LPCWSTR)]

    # ALLOWUNDO (Recycle Bin) | NOCONFIRMATION | SILENT | NOERRORUI | WANTNUKEWARNING (ask before a permanent delete)
    flags = 0x40 | 0x10 | 0x4 | 0x400 | 0x4000
    op = SHFILEOPSTRUCTW(None, 3, str(path) + "\0\0", None, flags, False, None, None)  # 3 = FO_DELETE
    code = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
    if code or op.fAnyOperationsAborted or path.exists():
        raise OSError(f"Windows could not move the photo to the Recycle Bin (code {code}). Nothing was removed from the sheet.")


def delete_photo(values):
    """Remove a photo: the file in fotos/ and its row in data/fotos.csv. The file goes first, so if that fails
    the row (with its captions and tags) is still there."""
    arquivo = str(values.get("arquivo") or "").strip()
    target = (FOTOS / arquivo).resolve()
    if not arquivo or not target.is_relative_to(FOTOS.resolve()) or target.suffix.lower() not in IMAGE_EXT:
        raise ValueError("not a photo inside fotos/")
    had_file = target.is_file()
    if not had_file and not any(r["arquivo"] == arquivo for r in read_csv()[1]):
        raise ValueError("this photo no longer exists; reload the page")
    used = pages_using(arquivo)
    if used:
        raise ValueError(f"this photo is placed directly on a page ({', '.join(used)}). Take it out of the page first")
    if had_file:
        remove_file(target)
    header, rows = read_csv()
    kept = [r for r in rows if r["arquivo"] != arquivo]
    if len(kept) != len(rows):
        write_csv(header, kept)
    return {"ok": True, "deleted": arquivo}


def run_check():
    """Run the site's own data build (validates every tag and story link)."""
    node = shutil.which("node")
    if not node:
        return {"ok": False, "output": "Node.js was not found, so the site check can't run here."}
    p = subprocess.run([node, "scripts/build-conteudo.mjs"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return {"ok": p.returncode == 0, "output": (p.stdout + p.stderr).strip()}


# ---------- translation (optional: needs `pip install anthropic` and an Anthropic API key) ----------

TRANSLATE_MODEL = "claude-opus-5-5"
LANG_NAMES = {"pt": "Brazilian Portuguese", "en": "English"}
TRANSLATE_SYSTEM = """You translate short photo captions for O Chamado, a bilingual (Brazilian Portuguese and English) \
memorial website for the Brazil Porto Alegre North Mission of The Church of Jesus Christ of Latter-day Saints, 1997-2000.

Rules:
- Reply with only the translated caption: no quotation marks, notes or alternatives.
- Keep it short and plain, like the original. Don't add or leave out information.
- Keep names of people and places as they are (Cruzeiro, Novo Hamburgo, Santa Rosa, Cruz Alta, Porto Alegre).
- Church terms: ward = ala ("Porto Alegre 1st Ward" = "Porto Alegre Ala 1"), branch = ramo, zone = zona, \
district = distrito, mission home = casa da missão, mission office = escritório da missão, zone meeting = reunião de zona, \
district meeting = reunião de distrito, baptism = batismo, MTC = CTM, missionary = missionário.
- Titles before a name are always capitalized: Elder = Élder, President = Presidente. For sister missionaries and the \
mission president's wife, Portuguese uses "Síster" (with the accent, never "irmã"): Sister Woodward = Síster Woodward. \
For local members, Sister/Brother = Irmã/Irmão.
- End with a period only if the caption is a complete sentence. If the original has no final period, don't add one.
- Dates: "dezembro de 1997" = "December 1997".
"""


def _anthropic():
    """The SDK module, or None if it isn't installed."""
    try:
        import anthropic
        return anthropic
    except ImportError:
        return None


def _saved_api_key():
    """ANTHROPIC_API_KEY from this process, or (on Windows) the one saved for the user by set-api-key.bat or
    `setx`, read fresh each time so a key saved while the app is running works without a restart."""
    key = os.environ.get("ANTHROPIC_API_KEY")
    if key:
        return key
    if sys.platform == "win32":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
                return winreg.QueryValueEx(k, "ANTHROPIC_API_KEY")[0] or None
        except OSError:
            return None
    return None


def translate_status():
    """Whether the Translate buttons can work, and if not, why (shown on the page)."""
    anthropic = _anthropic()
    if anthropic is None:
        return {"available": False, "reason": "Translation needs the Anthropic package: py -3 -m pip install anthropic"}
    if not (_saved_api_key() or os.environ.get("ANTHROPIC_AUTH_TOKEN") or shutil.which("ant")):
        return {"available": False, "reason": "Translation needs an Anthropic API key: double-click tools/photo-tagger/set-api-key.bat (see README)"}
    return {"available": True, "reason": ""}


def translate(text, target):
    """Translate one caption into `target` ("pt" or "en") with Claude, following the site's conventions."""
    text = " ".join(str(text or "").split())
    if not text:
        raise ValueError("nothing to translate")
    if target not in LANG_NAMES:
        raise ValueError("target must be 'pt' or 'en'")
    anthropic = _anthropic()
    if anthropic is None:
        raise ValueError(translate_status()["reason"])
    source = "en" if target == "pt" else "pt"
    try:
        key = _saved_api_key()
        # The saved key if there is one; otherwise the SDK's own lookup (ANTHROPIC_AUTH_TOKEN, `ant auth login`).
        client = anthropic.Anthropic(api_key=key) if key else anthropic.Anthropic()
        response = client.beta.messages.create(
            model=TRANSLATE_MODEL,
            max_tokens=4000,
            output_config={"effort": "low"},  # a caption is a small, routine task
            # If the model declines (rare for captions), the API re-runs the request on a fallback model.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            system=TRANSLATE_SYSTEM,
            messages=[{"role": "user", "content": f"Translate this caption from {LANG_NAMES[source]} into {LANG_NAMES[target]}:\n\n{text}"}],
        )
    except anthropic.AuthenticationError:
        raise ValueError("The Anthropic API key was rejected. Check ANTHROPIC_API_KEY (see the README).")
    except anthropic.PermissionDeniedError:
        raise ValueError("This Anthropic API key isn't allowed to use this model.")
    except anthropic.RateLimitError:
        raise ValueError("Anthropic rate limit reached; wait a moment and try again.")
    except anthropic.APIConnectionError:
        raise ValueError("Couldn't reach Anthropic. Check the internet connection.")
    except anthropic.APIStatusError as e:
        raise ValueError(f"Anthropic API error ({e.status_code}): {e.message}")
    except anthropic.AnthropicError as e:  # e.g. no credentials found
        raise ValueError(f"Translation isn't set up: {e}")
    if response.stop_reason == "refusal":
        raise ValueError("The model declined to translate this caption. Please translate it by hand.")
    out = "".join(b.text for b in response.content if b.type == "text").strip().strip('"“”').strip()
    if not out:
        raise ValueError("The model returned no translation.")
    return {"ok": True, "text": out, "model": response.model}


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
            if self.path == "/api/delete":
                return self.send_json(delete_photo(payload))
            if self.path == "/api/translate":
                return self.send_json(translate(payload.get("text"), payload.get("to")))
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
