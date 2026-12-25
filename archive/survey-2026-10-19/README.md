# The survey of 19 October 2026, frozen

This folder holds the detailed survey *On the Dynamics of LLM Agent Swarms* (Russian: «Динамика роёв LLM-агентов») exactly as it was published at `survey-2026-10-19.html`: the 3 October 2026 analysis with the dated supplement of 19 October. In this folder it keeps that title and that date; the pages on the site differ from it in the few places listed below.

- `site/`: the page of each language, the former page addresses that forward to it (`ch01.html` … `full.html`), and every file those pages load or offer: the style sheet, the scripts, 46 figure files and 30 charts with their web sizes, four dated data files. 186 files.
- `content/`: the Markdown the pages were rendered from, 16 files per language and `FORMAT.md`.
- `manifest.json`: every file with its size and SHA-256; the 46 original figure files in `assets/figures/` that must keep their bytes; the data files the renderer read.

`site/`, `content/` and `manifest.json` are never rewritten. `scripts/build_site.py` copies `site/` from here into the built site and checks each file against the manifest; it renders nothing of this survey from the current `content/`. The current `content/` goes on changing and feeds the newer surfaces. A new derivative of a figure or a recomputed chart gets a new path, so the figures and charts of this page stay the way they were.

## How the pages on the site differ

184 of the 186 files are published byte for byte. Since 25 December 2026 the other two, `en/survey-2026-10-19.html` and `ru/survey-2026-10-19.html`, are published with the replacements listed as `EDITS` in `scripts/archive.py`:

- The page title is “Survey of 19 October 2026 · On the Dynamics of LLM Agent Swarms” (Russian: «Обзор от 19 октября 2026 · Динамика роёв LLM-агентов»). The stored English page has the full title of the technical report there.
- The head names the page's own address as canonical and gives the addresses of both languages in full, with the English page as the default (`x-default`).
- A line at the top leads to the new edition of the report, of 22 December 2026, at https://awesome-agent-swarms.ai/paper/.
- The links “Technical report · 15 November”, “Technical report” and “paper page” (Russian: «Технический отчёт · 15 ноября», «Технический отчёт», «страница статьи») open the record of the November edition, https://awesome-agent-swarms.ai/paper/#november-2026.
- The links to the PDF and to the ZIP open the files of 15 November 2026 from commit `9e1e8f9d24b6f2b412e1362629a24492e2bcdf9b`.

The heading and the text of the survey are the same as here. The build stops if a replacement does not find exactly the places it is meant for.

```
python scripts/archive.py                    # the store and the original figures match the manifest, the copies in site/ match the store with EDITS
python scripts/archive.py --reproduce DIR    # the renderer, fed content/ from this folder, still gives these pages
```

The second command is a diagnostic. It also depends on the renderer's code and data staying as they were on the day of the freeze, 17 November 2026; the bytes in `site/` do not.

The page's “How to cite” names the edition of 15 November 2026. In the store the links to the report, its PDF and its ZIP lead to `../paper/`, which lives outside this folder and holds the current edition; that is why the pages on the site point to November instead. The November edition has no page of its own: its record is a section of https://awesome-agent-swarms.ai/paper/.
