# Content format

`content/ru/` and `content/en/` hold the survey's text: one Markdown file per chapter, the same file name in both
languages. The two languages are parallel: the same blocks, cards, figures, tables and links in the same order.
`scripts/check_content.py` checks syntax and RU/EN parity.

This text is current and goes on changing. It feeds the research blocks of the Field page (`site/<lang>/index.html`,
`delivery/Swarm-Field-*.html`): `scripts/field_research.py` takes a card by its id, shows its `lead:` line as the result
and its body as what opens, with its figures. Which cards a block shows, and its connecting text, are in
`field/{ru,en}.json` under `"research"`. Every card of these files stands in exactly one block of that page
(`scripts/check_field.py` fails otherwise), so a link between cards stays on the page. The page also takes: the
`:::timeline` of `ch02.md` (the chronicle in the scale block), the `!fig dash_*` lines of `ch01.md` (the six charts of the
3 October snapshot, shown as dated history), each chapter's `:::related` table (the list at the end of a block), the table
that `ch05.md` keeps after its related-work list (physical swarms), and a figure that a chapter shows outside any card
(it joins the card of the work that `data/figures.json` names). A reference to a chapter in a card (`гл. 4`, `Chapter 5`)
becomes a link to the block that holds that chapter's works (`"chapters"` in `field/ru.json`). A card of a work added after
19 October stands in the section of the argument it belongs to, like any other card; its date is in its tag. `COVERAGE.md`
(`scripts/coverage_map.py`) lists where every earlier card, figure and added record is on the page.

The detailed survey of 19 October 2026 (`site/<lang>/survey-2026-10-19.html`) is no longer rendered from these files.
Its pages are frozen in `archive/survey-2026-10-19/` together with the Markdown they were rendered from, and
`scripts/build_site.py` copies them from there; see that folder's README. `scripts/check_coverage.py` and
`scripts/check_scenes.py` check the frozen pages against the frozen Markdown. What this file says below about parts,
plates, native scenes and addresses of "the single page" describes that survey's renderer (`scripts/build_site.py`,
`scripts/longread.py`, `scripts/scenes.py`, `scripts/site_story.py`), which reads the frozen copy.

## Files

| File | Page |
|---|---|
| `index.md` | Cover (the intro under the prologue), the ten findings (set in the epilogue), the note on cards and labels (reference appendix) |
| `ch01.md` … `ch11.md` | Chapters 1–11 (1 field overview, 2 chronicle, 3–10 themes, 11 open questions) |
| `atlas.md` | Chapter 12: atlas of all works (table is generated) |
| `glossary.md` | Glossary |
| `sources.md` | Generated list of sources |
| `about.md` | Authorship, method, rights, how to cite |

## Front matter

```
---
page: ch04
num: 4
title: Экономика роя: что покупает параллельность
nav: Экономика роя
lead: Одна-две фразы о вопросе главы (для карты глав и шапки страницы).
---
```

`page` and `num` are identical in both languages. `nav` is a short title for menus (≤ 4 words).

## Blocks

A block opens with `:::kind args` on its own line and closes with `:::` on its own line. Blocks do not nest.

| Block | Meaning |
|---|---|
| `:::card <work-id>` | Full card of a key work. Optional first line `lead: …` (one-sentence takeaway). The body is ordinary Markdown: connected paragraphs, lists or a table, in whatever order the work needs; no fixed headings or labels are required. A paragraph may still open with a bold run-in label (`**Caveats.**`), which is set as a label. Figures inside with `!fig`. |
| `:::short <work-id>` | Short card: optional `lead: …` line, then one paragraph (or a short list). |
| `:::callout <Title>` | Boxed explanation (how to read numbers, definitions). |
| `:::timeline` | One event per line: `DD.MM.YYYY | text`. The date field is kept byte-identical in RU and EN; the builder formats it per language. |
| `:::takeaways` | Chapter summary (≤ 5 bullets). Replaces the old «Главное в главе» heading. |
| `:::findings` | The ten findings, set in the epilogue before Chapter 11: a numbered list. If an item opens with a bold sentence, the site sets it as the item's headline; items without one render as plain paragraphs. |
| `:::related` | Wraps one Markdown table «Ещё по теме» / "Related work" (columns: work, who/when, one line). Rendered as a list on all viewports. |
| `:::cover` | `index.md` only: `kicker:`, `title:`, `subtitle:`, `lede:`, `meta:` lines. On the site it becomes the intro under the topology scene, followed by the route through the parts; large counts are read from `data/stats.json`; parts of `meta` separated by ` · ` that contain `{{stat:…}}` are omitted to avoid repeating those counts. |
| `:::corpus`, `:::sources` | Placeholders filled by the builder. |

`<work-id>` is the canonical ID from the current catalogue (`scripts/catalogue.py`, `current()`): `data/works.json` (the
registry as of 3 October 2026, see `data/interface.md`), the supplement of 19 October (`updates/2026-10-19/catalogue.json`,
checked against the registry's bytes) and the records added since (`updates/2026-11-12/map-catalogue.json`,
`updates/2026-11-17/additions.json`). Never invent or rename IDs; a new work gets its record first. Cards of works a supplement added are tagged with its
date instead of an evidence class and topics: those works are outside the analytic corpus, so they carry no class, topic
or scale. Their display fields (titles, authors, organizations, status, the dated note) are in
`data/i18n/passports_2026-10-19.json`.

## Figures

`!fig <file> | caption | credit` on its own line (inside or outside a card). `<file>` is a file name in `assets/figures/` (or `assets/charts/` for the review's own charts, names starting with `dash_`). Captions and credits are translated; file names are not.

A file in `assets/figures/` is the original as its source serves it and is never replaced: the frozen survey shows the 46 files it had on 19 October, pinned by hash in its manifest. A figure of a newly added work is a new file there, with its record (source address, rights, hash) in `data/figures-2026-11.json`. The Field page shows a derivative of each figure it uses, made by `scripts/build_field_figures.py` into `assets/field/figures/`.

## Links

- External links are ordinary Markdown links; URLs are byte-identical in RU and EN.
- Link to a card anywhere on the site: `[text](#w-<work-id>)`; the builder points it to the right page.
- Chapter references such as `гл. 4`, `глава 5` / `Ch. 4`, `Chapter 5` are linked automatically.

## Tables

Ordinary Markdown pipe tables. The builder wraps every table in a horizontally scrollable box with a scroll hint; keep the first column short.

## The single page

Order (scripts/longread.py): title screen and prologue (the stage, #how) → intro and route → Part I (chapters 1–3) → Part II (4–6) →
Part III (7–10) → epilogue (the ten findings, chapter 11, the atlas as chapter 12) → reference appendix (glossary, cards
and labels, sources, about). Each part opens with a short statement; each chapter opens with a plate (number, title, the
lead's question and answer, counts) that pins while the chapter's sheet slides over it. Chapter Markdown headings become
`h3`/`h4` under the chapter's `h2`. The section "How to read the cards" of `ch01.md` and the index's note on labels move to
the appendix ("Cards and labels") with their ids, so the reading flow carries no reading instructions.

The design is B «Контекст» (chosen on 19 October 2026 from design-20261019/, which stays as it was): near-black with lime and
coral, every agent a context window drawn as a tower of blocks. The prologue is a sticky stage beside thirteen text steps
(`#how-1` … `#how-13`; the three schemes also keep `#m-ind`, `#m-coord`, `#m-mem`): the step being read sets the stage's state,
scrolling stays native, and without JavaScript or with reduced motion every scheme shows a static figure of its end state.
Part openers draw each chapter as a window with one block per card (lime: added on 19 October). The motion switch in the
top bar (`html.paused`) holds every scene and animation. Table heads, callout titles and scene control labels are set in
capitals; Greek letters in them keep their case (the build wraps them in `span.gk`, so λ never becomes Λ). Styles for the
prologue's static figures name `figure.static`: a bare `.static` would also match `html.static`, the reduced-motion root.

Native scenes sit at hooks in `PLACE` (scripts/longread.py): `fig:<file>` replaces one of the survey's own charts and keeps its
number and caption (the static PNG stays linked under it); `after:<card>`, `before:<card>`, `callout:<k>`, `table:<k>` place a
scene by a card, a callout or a table. Every scene's markup is its end state, so the page reads the same without JavaScript or with
reduced motion. A scene marked *Survey data* computes its numbers from `data/works.json`; *Card data* and *Schematic* scenes
quote only numbers from the card next to them, and the motion between them is illustrative. Where a schematic computes numbers of
its own (the λ rule, the consensus toy model), the scene says it is a calculation or a toy, not a measurement.
`scripts/check_scenes.py` (part of `make check`) checks every quoted number against its card and recomputes the toy model.

## Supplements

A dated supplement changes the text in place, in both languages and in the same block order. A section heading it adds is
marked in the Markdown, `## Heading {: .upd }`; such headings, and the titles of cards it adds, take ids of their own
(`#chNN-u-K`) and leave the counter of the former section ids (`#chNN-s-K`) untouched. `scripts/check_coverage.py --prev
<a copy of the previous site/>` lists every sentence of the previous edition that changed, each with its reason.

## Addresses

Ids on the single page are unique and stable:

| Former address | On the single page |
|---|---|
| `chNN.html`, `glossary.html`, `about.html` | `survey-2026-10-19.html#chNN`, `#glossary`, `#about` |
| `atlas.html`, `sources.html` | `#atlas`, `#sources` |
| `chNN.html#s-K` (section headings, card titles) | `#chNN-s-K` (the same counter) |
| `chNN.html#fig-K`, `#zoom-K` | `#chNN-fig-K` |
| `#w-<work>`, `#a-<work>`, `#src-<page>`, `#s-<work>` | unchanged |
| `full.html#p-chNN`, `#chNN-s-K`, `#fig-N` | `#chNN`, unchanged, the figure's new id |
| `index.html#how`, `#survey`, `#scale`, `#findings`, `#agensh`, `#chapters`, `#howto`, `#s-1` | kept on the single page; the Field page sends any such fragment on to `survey-2026-10-19.html` |

The former pages remain as small files: with JavaScript they forward the fragment to its new place at once; without it
they list their sections, cards and figures as links, and the addressed one is highlighted (`:target`).
