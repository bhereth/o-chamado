# Photo tagger

A small local app for captioning and tagging the photos in `data/fotos.csv`. It runs only on your computer and is never published: Quarto only publishes `index.qmd`, `woodward/` and the folders listed in `_quarto.yml`.

## Start it

Double-click **`start.bat`**, or from the `o-chamado` folder run:

```
py -3 tools/photo-tagger/app.py
```

It opens in your browser at http://127.0.0.1:8777 . Close the window (or press Ctrl+C) to stop it. It needs only Python 3, with nothing to install. The **Check site data** button also needs Node.js, which the site build already uses.

## What it does

- **List of photos** on the left, with filters: *All*, *Needs caption* (a missing Portuguese or English caption) and *Not in sheet* (files in `fotos/` with no row yet), plus a search box.
- **Editor** on the right: the photo large on a dark background, and fields for month, courtesy, both captions and tags.
- **Tags:** type part of an area, zone, missionary or story title and pick from the suggestions (from `data/photo-tag-reference.csv` and `historias/*.json`). With a month filled in, typing `arrival` or `departure` suggests the right tag. Tags it doesn't know are shown in red.
- **Checks as you type:** month format, a missing caption, a final period (keep it only for full sentences), lowercase titles before names (Élder, Síster, Presidente, Irmã…), and “Sister” instead of “Síster” in Portuguese.
- **Save** (Ctrl+S), or **Save & next**. Alt+← / Alt+→ move between photos.
- **Delete photo…** asks first, then sends the file to the Recycle Bin and removes its row from `fotos.csv`. Photos placed directly on a page (the carousel, the temple photos) are refused: take them out of the page first. To take the photo off the live site, render and publish. Earlier versions stay in the Git history.
- **Check site data** runs the site's own data build (`scripts/build-conteudo.mjs`), which validates every tag and story link, and shows its output.

## Translate buttons (optional, AI)

Under each caption, **Translate → English** / **Traduzir → português** fill in the other caption with a translation by Claude (Anthropic's AI model, `claude-opus-5-5`). The translation follows the site's rules: names and places unchanged, titles like Élder / Síster / Presidente capitalized, “Síster” in Portuguese, no final period unless it's a full sentence. It only fills in the field: read it, fix it if needed, then Save.

One-time setup:

1. Install the package: `py -3 -m pip install anthropic`
2. Create an API key at https://console.anthropic.com (Settings → API Keys; the account needs a little prepaid credit).
3. Double-click **`set-api-key.bat`** in this folder and paste the key when asked (it is hidden as you type). It is saved for your Windows user as `ANTHROPIC_API_KEY`. Reload the tagger page: the Translate buttons turn on, with no restart needed. (Alternative: `setx ANTHROPIC_API_KEY "sk-ant-..."` in a terminal.)

The key stays on your computer: it is read by the app's local server and never written into the repository or sent to the browser page. Each translation costs a fraction of a cent. The caption text (including any names in it) is sent to Anthropic to be translated.

Without the package or a key, the app works as before and the buttons say what's missing.

## How it saves

Each save re-reads `data/fotos.csv`, changes only that photo's row (or adds it at the end), and writes the file back in the same format: UTF-8 with BOM, the same columns, the same quoting. Rows edited elsewhere are kept. The previous version is copied to `backups/` first (the last 30 are kept; that folder is not committed).

After tagging, generate and publish the site as usual (see `COMO-ADICIONAR-FOTOS-E-HISTORIAS.md`, **Publicar**).
