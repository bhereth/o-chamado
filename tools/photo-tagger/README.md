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
- **Check site data** runs the site's own data build (`scripts/build-conteudo.mjs`), which validates every tag and story link, and shows its output.

## How it saves

Each save re-reads `data/fotos.csv`, changes only that photo's row (or adds it at the end), and writes the file back in the same format: UTF-8 with BOM, the same columns, the same quoting. Rows edited elsewhere are kept. The previous version is copied to `backups/` first (the last 30 are kept; that folder is not committed).

After tagging, generate and publish the site as usual (see `COMO-ADICIONAR-FOTOS-E-HISTORIAS.md`, **Publicar**).
