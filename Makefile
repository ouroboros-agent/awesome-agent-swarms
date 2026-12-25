PY ?= .venv/bin/python
S ?= research-archive

.PHONY: all site field figures check charts catalog registry preserve archive-reproduce qa qa-features qa-regress qa-field qa-research qa-first-screen showcase coverage
all: charts site field catalog check

venv:
	python3 -m venv .venv && $(PY) -m pip install -r requirements.txt

registry:            ## rebuild data/works.json from the October tree (read-only)
	$(PY) scripts/build_registry.py $(S)
	$(PY) scripts/build_figures_registry.py $(S)
	$(PY) scripts/identity_audit.py $(S)
	$(PY) scripts/preservation_map.py $(S)

charts:              ## the survey's own corpus charts (assets/charts/) and the README's variant of the scale chart (assets/readme/)
	$(PY) scripts/build_charts.py
	$(PY) scripts/build_readme_scale_chart.py

site:                ## site/: the Field pages (index.html), the root page, and the survey of 19 October with its former addresses, copied from archive/survey-2026-10-19/ (its two pages with the replacements listed in scripts/archive.py)
	$(PY) scripts/build_site.py --check

field:               ## delivery/Swarm-Field-RU.html and -EN.html: the self-contained Field files (also rewrites site/<lang>/index.html and the figures in site/assets/field/)
	$(PY) scripts/build_field.py

figures:             ## derivatives of the figures the Field page shows (assets/field/figures/, data/field-figures.json); the originals in assets/figures/ are not touched
	$(PY) scripts/build_field_figures.py

catalog:             ## CATALOG.md, CATALOG.ru.md, RIGHTS.md, updates/2026-12-22/references.bib, README.md, README.ru.md, and the coverage map (COVERAGE.md, data/coverage-2026-11.json)
	$(PY) scripts/build_catalog.py
	$(PY) scripts/build_readme.py
	$(PY) scripts/coverage_map.py
	$(PY) scripts/scale_types.py --write

check:               ## the frozen survey against its manifest; syntax + RU/EN parity of content/; the survey's scene numbers against its own cards; figure derivatives; Field parity, research blocks, map and exports; the December sources
	$(PY) scripts/archive.py
	$(PY) scripts/check_content.py
	$(PY) scripts/check_scenes.py
	$(PY) scripts/build_field_figures.py --check
	$(PY) scripts/scale_types.py
	$(PY) scripts/coverage_map.py --check
	$(PY) scripts/check_field.py
	$(PY) scripts/check_december.py

archive-reproduce:   ## the kept renderer, fed the frozen Markdown, still gives the frozen pages of 19 October; OUT=<dir outside the repository>
	$(PY) scripts/archive.py --reproduce $(if $(OUT),$(OUT),/tmp/survey-2026-10-19-reproduced)

coverage:            ## every card, figure, link, heading and block of the frozen Markdown is on the survey page of 19 October (OLD=<dir>: a former multipage build; PREV=<dir>: the previous single-page edition)
	$(PY) scripts/check_coverage.py $(if $(OLD),--old $(OLD)) $(if $(PREV),--prev $(PREV))

preserve:            ## RU preservation against the October source (needs S)
	$(PY) scripts/check_content.py --source $(S) --no-parity

qa:                  ## real-browser checks of the single page (Chrome + WebKit; phone, desktop, wide; no-JS; former pages forward)
	$(PY) scripts/qa_browser.py

qa-features:         ## scenes move/stop/pause, reduced motion, language keeps the place, Back, viewer, atlas, README render
	$(PY) scripts/qa_features.py

qa-field:            ## the Field pages and exports from file:// in Chromium and WebKit (desktop, phone, no-JS, reduced motion, map, keyboard, language link); OUT=<dir>
	$(PY) scripts/qa_field.py $(OUT)

qa-research:         ## the research blocks in Chromium and WebKit from file://: addresses, cards opening and the scenes after them, the canvas at rest behind text, the figure viewer, no JavaScript, reduced motion, turning the phone, the language link; OUT=<new dir>
	$(PY) scripts/qa_field_research.py $(if $(OUT),$(OUT),qa/research)

qa-first-screen:     ## the Field pages' first screen in Chromium and WebKit at 14 phone and 9 tablet and desktop window sizes, four schemes each: the figure keeps its size, nothing lies over text, labels do not clash, the animation runs; also reduced motion, turning the phone, no JavaScript, the keyboard where the first screen is taller than the window; OUT=<dir>
	$(PY) scripts/showcase/hero_probe.py $(if $(OUT),$(OUT),qa/first-screen) --label site --strict --states --page ru=site/ru/index.html --page en=site/en/index.html

showcase:            ## two videos of the Field page from real browser frames (needs ffmpeg): every part of the page in under 25 s, or BOARD=teaser for the selection of 15 November 2026; OUT=<dir>, see scripts/showcase/README.md
	$(PY) scripts/showcase/render.py $(if $(OUT),$(OUT),qa/showcase) --kind mobile $(if $(BOARD),--board $(BOARD))
	$(PY) scripts/showcase/render.py $(if $(OUT),$(OUT),qa/showcase) --kind desktop $(if $(BOARD),--board $(BOARD))

qa-regress:          ## the defects found in the final reviews stay fixed: atlas place after search/filter/reset, scenes settle in every layout, theme and skip focus keep the place, no-JS former-page entries, λ labels, phone legend
	$(PY) scripts/qa_regress.py
