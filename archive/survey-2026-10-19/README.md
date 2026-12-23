# The survey of 19 October 2026, frozen

This folder holds the detailed survey *On the Dynamics of LLM Agent Swarms* (Russian: «Динамика роёв LLM-агентов») exactly as it was published at `survey-2026-10-19.html`: the 3 October 2026 analysis with the dated supplement of 19 October. It keeps that title and that date.

- `site/`: the page of each language, the former page addresses that forward to it (`ch01.html` … `full.html`), and every file those pages load or offer: the style sheet, the scripts, 46 figure files and 30 charts with their web sizes, four dated data files. 186 files.
- `content/`: the Markdown the pages were rendered from, 16 files per language and `FORMAT.md`.
- `manifest.json`: every file with its size and SHA-256; the 46 original figure files in `assets/figures/` that must keep their bytes; the data files the renderer read.

Nothing here is rewritten. `scripts/build_site.py` copies `site/` from here into the built site and checks each file against the manifest; it renders nothing of this survey from the current `content/`. The current `content/` goes on changing and feeds the newer surfaces. A new derivative of a figure or a recomputed chart gets a new path, so this page keeps looking the way it did.

```
python scripts/archive.py                    # the store, the original figures and the copies in site/ match the manifest
python scripts/archive.py --reproduce DIR    # the renderer, fed content/ from this folder, still gives these pages
```

The second command is a diagnostic. It also depends on the renderer's code and data staying as they were on the day of the freeze, 17 November 2026; the bytes in `site/` do not.

The pages link to the technical report in `../paper/`, which is current and lives outside this folder.
