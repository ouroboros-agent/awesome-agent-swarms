#!/usr/bin/env python3
"""Real-browser checks of the research blocks of the Field page, in Chromium and WebKit.

  python scripts/qa_field_research.py OUT [--engines chromium,webkit] [--langs ru,en] [--built DIR]

DIR: a folder with delivery/ and site/ (build_site.py --out, build_field.py --out); the repository's own without it.
OUT must not exist; it keeps the hashes of the pages, one line per check (checks.jsonl), a summary and the screenshots,
failures included. The self-contained files are copied into an empty folder and opened from there; a request to anything
but the file itself counts as a failure. Nothing here scrolls, clicks or focuses between an action under test and its
assertion unless the scenario says so.

Scenarios, per engine and language:
  alone        the delivered file opens alone: no request, no page error, no sideways scroll (desktop and phone)
  address      #r-<block>, #w-<featured>, #w-<card in the shelf> (it opens) and #f-<figure in a closed card> land under
               the header; the old #sN-M addresses still land on their steps
  december     the comparisons of 22 December inside the blocks: their addresses, first-hand and by a link in a step's
               card, land under the header; a source's address opens the list of readings and lands on its row; the steps
               below the opened list are found where they now are
  reflow       opening and closing cards changes the block's height; the steps after it are found where they now are
  rest         while the window is wholly inside the opaque part of a block the canvas is not redrawn; in a scene it is
  viewer       a click on a figure opens it large, a click on the picture switches its size, Escape closes, focus returns
  no-js        without JavaScript the block reads, the cards open, the figures are in the page
  reduced      with reduced motion the block reads the same and nothing animates behind it
  rotation     a phone is turned and turned back: on the first scheme, where the first screen has no excess height, deep
               in a research block, and deep in a scene (the place lost there before 17 November 2026 is kept now)
  language     (site pages) the language link carries the place inside a block; an address of this page stays here and
               an address only the survey of 19 October has still goes there
"""
import argparse
import hashlib
import json
import os
import shutil
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DESK, PHONE, LAND = (1440, 900), (393, 659), (734, 343)
BLOCK, FEATURED, SHELF, SHELF_FIG = "r-consensus", "w-ringelmann-effect", "w-flag-game", "f-okawa-biased-consensus-fig1"
RUN_FIRST, RUN_LAST = "r-memory", "r-consensus"     # the run of joined blocks between scenes 4 and 5: its first and its last block
ONLY_SURVEY = "ch04"              # an address of the survey of 19 October that the Field page does not have

STATE = """() => {
  const top = document.querySelector('.top').offsetHeight, on = document.querySelector('.step.on'), w = document.getElementById('where');
  const rs = document.getElementById('r-consensus'), r = rs.getBoundingClientRect();
  const shown = m => { for (let e = m; e && e !== rs; e = e.parentElement) { const p = e.parentElement; if (p && p.tagName === 'DETAILS' && !p.open && e.tagName !== 'SUMMARY') return false; } return true; };
  let mark = null;   // the first piece of the block's text that is laid out and begins below the header
  for (const m of rs.querySelectorAll('h2,h3,h4,p,li,dl,summary,figure')) { if (!shown(m)) continue; const q = m.getBoundingClientRect(); if (q.height > 0 && q.top >= top + 10) { mark = { text: m.textContent.trim().slice(0, 60), off: Math.round(q.top - top) }; break; } }
  return { y: Math.round(scrollY), h: innerHeight, w: innerWidth, where: w.classList.contains('on') ? w.textContent.trim() : '', step: on ? on.id : '',
           blockTop: Math.round(r.top), blockBottom: Math.round(r.bottom), mark, overflow: document.documentElement.scrollWidth > innerWidth + 1,
           open: [...rs.querySelectorAll('details[open]')].map(d => d.id || d.className), lang: (document.getElementById('lang') || {}).href || '' };
}"""
TOP_OF = "id => { const e = document.getElementById(id); return e ? Math.round(e.getBoundingClientRect().top - document.querySelector('.top').offsetHeight) : null; }"
COUNT_DRAWS = """() => { window.__draws = 0; const p = CanvasRenderingContext2D.prototype, f = p.clearRect; p.clearRect = function () { window.__draws++; return f.apply(this, arguments); }; }"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path)
    ap.add_argument("--engines", default="chromium,webkit")
    ap.add_argument("--langs", default="ru,en")
    ap.add_argument("--built", type=Path, default=ROOT)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    rows = []

    def record(name, ok, **detail):
        row = dict(name=name, ok=bool(ok), **detail)
        rows.append(row)
        with (args.out / "checks.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(("PASS " if ok else "FAIL ") + name, flush=True)

    langs = args.langs.split(",")
    built = args.built.resolve()
    delivery = {l: built / "delivery" / f"Swarm-Field-{l.upper()}.html" for l in langs}
    site = {l: built / "site" / l / "index.html" for l in langs}
    (args.out / "sources.json").write_text(json.dumps({k: {l: {"path": os.path.relpath(p, ROOT), "bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                                                         for l, p in d.items()} for k, d in (("delivery", delivery), ("site", site))}, indent=1))
    tmp = Path(tempfile.mkdtemp(prefix="field-research-qa-"))
    alone = {}
    for l, p in delivery.items():
        (tmp / l).mkdir()
        alone[l] = tmp / l / p.name
        shutil.copy(p, alone[l])

    def context(browser, size, **kw):
        ctx = browser.new_context(viewport={"width": size[0], "height": size[1]}, device_scale_factor=2 if size[0] < 760 else 1,
                                  has_touch=size[0] < 760, color_scheme="dark", **kw)
        ctx.bad = []
        ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("file:", "data:", "about:")) else (ctx.bad.append(r.request.url), r.abort()))
        return ctx

    def page(ctx, url, wait=600):
        pg = ctx.new_page()
        pg.errors = []
        pg.on("pageerror", lambda e: pg.errors.append(str(e)))
        pg.on("console", lambda m: pg.errors.append("console: " + m.text) if m.type == "error" else None)
        pg.goto(url, wait_until="load")
        pg.wait_for_timeout(wait)
        return pg

    with sync_playwright() as pw:
        for engine in args.engines.split(","):
            browser = getattr(pw, engine).launch()
            try:
                for lang in langs:
                    url, tag = alone[lang].as_uri(), f"{engine}-{lang}"

                    # ---- alone, and the first look at the block
                    for label, size in (("desktop", DESK), ("phone", PHONE)):
                        with context(browser, size) as ctx:
                            pg = page(ctx, url + "#" + BLOCK, 900)
                            st = pg.evaluate(STATE)
                            pg.screenshot(path=str(args.out / f"{tag}-{label}-block.png"))
                            record(f"{tag} alone {label}", not ctx.bad and not pg.errors and not st["overflow"] and abs(pg.evaluate(TOP_OF, BLOCK) - 20) <= 4,
                                   requests=ctx.bad, errors=pg.errors, state=st, block_top=pg.evaluate(TOP_OF, BLOCK))

                    # ---- addresses
                    with context(browser, DESK) as ctx:
                        for frag, want_open in ((FEATURED, None), (SHELF, SHELF), (SHELF_FIG, None)):
                            pg = page(ctx, url + "#" + frag, 900)
                            top, st = pg.evaluate(TOP_OF, frag), pg.evaluate(STATE)
                            vis = pg.evaluate("id => { const e = document.getElementById(id), r = e.getBoundingClientRect(); return r.height > 0 && r.top < innerHeight; }", frag)
                            ok = top is not None and abs(top - 20) <= 4 and vis and (want_open is None or want_open in st["open"]) and not pg.errors
                            if frag == SHELF_FIG:
                                pg.screenshot(path=str(args.out / f"{tag}-address-figure-in-card.png"))
                            record(f"{tag} address #{frag}", ok, top=top, visible=vis, open=st["open"], errors=pg.errors)
                            pg.close()
                        for frag, where in (("s3-6", "3 / 7"), ("s5-5", "5 / 7"), ("s0-1", "")):
                            pg = page(ctx, url + "#" + frag, 900)
                            st = pg.evaluate(STATE)
                            ok = (st["where"].startswith(where) and st["step"] == frag) if where else (st["where"] == "" and st["y"] > 0)
                            record(f"{tag} address #{frag} (old)", ok and not pg.errors, state=st, errors=pg.errors)
                            pg.close()

                    # ---- the December comparisons
                    for label, size in (("desktop", DESK), ("phone", PHONE)):
                        with context(browser, size) as ctx:
                            pg = page(ctx, url)
                            parts = pg.evaluate("[...document.querySelectorAll('.rs .dec, .rs .dec [id^=\"dec-\"]')].map(e => e.id).filter(i => i && !i.startsWith('dec-source-'))")
                            source = pg.evaluate("[...document.querySelectorAll('[id^=\"dec-source-\"]')].pop().id")
                            off = {}
                            for i in parts:
                                pg.evaluate("i => { location.hash = i; }", i); pg.wait_for_timeout(200)
                                off[i] = pg.evaluate(TOP_OF, i)
                            link = pg.locator('.step .card a[href^="#dec-"]').first
                            to = link.get_attribute("href")[1:]
                            link.evaluate("e => { const c = e.closest('.card').getBoundingClientRect(); scrollTo(0, scrollY + c.top - innerHeight * 0.45); }"); pg.wait_for_timeout(600)
                            link.evaluate("e => e.click()"); pg.wait_for_timeout(500)
                            by_link = pg.evaluate(TOP_OF, to)
                            pg.close()
                            pg = page(ctx, url + "#dec-fork", 1200)
                            cold = pg.evaluate(TOP_OF, "dec-fork")
                            pg.close()
                            pg = page(ctx, url + "#" + source, 1200)
                            row, shown = pg.evaluate(TOP_OF, source), pg.evaluate("i => { const e = document.getElementById(i); return e.closest('details').open && e.getBoundingClientRect().height > 0; }", source)
                            pg.screenshot(path=str(args.out / f"{tag}-{label}-december-source.png"))
                            pg.evaluate("() => { const c = document.querySelector('#s6-0 .card'), r = c.getBoundingClientRect(); scrollTo(0, scrollY + r.top - innerHeight * 0.45); }")
                            pg.wait_for_timeout(700)
                            below = pg.evaluate(STATE)
                            far = {i: t for i, t in {**off, "link to " + to: by_link, "cold dec-fork": cold, source: row}.items() if t is None or abs(t - 20) > 4}
                            record(f"{tag} december {label}", len(parts) >= 8 and not far and shown and below["step"] == "s6-0" and not below["overflow"] and not pg.errors and not ctx.bad,
                                   addresses=len(parts), off=far, source_shown=shown, step_below=below["step"], errors=pg.errors, requests=ctx.bad)

                    # ---- reflow: cards opened and closed, then the next scene is where the page says it is
                    for label, size in (("desktop", DESK), ("phone", PHONE)):
                        with context(browser, size) as ctx:
                            pg = page(ctx, url + "#" + BLOCK)
                            h0 = pg.evaluate("document.getElementById('r-consensus').getBoundingClientRect().height")
                            for wid in ("w-artificial-hivemind", "w-semantic-collapse", "w-okawa-biased-consensus"):
                                pg.locator(f"#{wid} > summary").scroll_into_view_if_needed()
                                pg.locator(f"#{wid} > summary").click()
                                pg.wait_for_timeout(250)
                            pg.locator(".fw-more > summary").first.scroll_into_view_if_needed()
                            pg.locator(".fw-more > summary").first.click()
                            pg.wait_for_timeout(300)
                            h1 = pg.evaluate("document.getElementById('r-consensus').getBoundingClientRect().height")
                            # the card of the next scene's first step is brought to the middle of the window by its own position
                            pg.evaluate("() => { const c = document.querySelector('#s5-0 .card'), r = c.getBoundingClientRect(); scrollTo(0, scrollY + r.top - innerHeight * 0.45); }")
                            pg.wait_for_timeout(700)
                            st = pg.evaluate(STATE)
                            pg.screenshot(path=str(args.out / f"{tag}-{label}-after-open-next-scene.png"))
                            ok_open = h1 > h0 + 400 and st["step"] == "s5-0"
                            pg.locator("#w-semantic-collapse > summary").scroll_into_view_if_needed()
                            pg.locator("#w-semantic-collapse > summary").click()
                            pg.wait_for_timeout(300)
                            pg.evaluate("() => { const c = document.querySelector('#s5-1 .card'), r = c.getBoundingClientRect(); scrollTo(0, scrollY + r.top - innerHeight * 0.45); }")
                            pg.wait_for_timeout(700)
                            st2 = pg.evaluate(STATE)
                            record(f"{tag} reflow {label}", ok_open and st2["step"] == "s5-1" and not pg.errors and not st2["overflow"],
                                   height_before=h0, height_after=h1, after_open=st, after_close=st2, errors=pg.errors)

                    # ---- rest: the canvas is not redrawn behind the opaque part of a block
                    with context(browser, DESK) as ctx:
                        ctx.add_init_script("(" + COUNT_DRAWS + ")()")
                        pg = page(ctx, url + "#" + FEATURED, 900)
                        pg.wait_for_timeout(3200)     # after a scene is set the agents take their places for 2.5 s, then the canvas rests
                        pg.evaluate("window.__draws = 0"); pg.wait_for_timeout(1000)
                        inside = pg.evaluate("window.__draws")
                        st = pg.evaluate(STATE)
                        pg.evaluate("() => { const c = document.querySelector('#s5-1 .card'), r = c.getBoundingClientRect(); scrollTo(0, scrollY + r.top - innerHeight * 0.45); }")
                        pg.wait_for_timeout(500); pg.evaluate("window.__draws = 0"); pg.wait_for_timeout(1000)
                        scene = pg.evaluate("window.__draws")
                        record(f"{tag} rest behind the block", inside == 0 and scene >= 20 and st["blockTop"] < -96 and st["blockBottom"] > st["h"] + 96,
                               draws_inside_block_per_second=inside, draws_in_scene_per_second=scene, state=st)

                    # ---- leaving a block: the scene after it is already set when the block's lower edge shows the canvas again
                    with context(browser, DESK) as ctx:
                        pg = page(ctx, url + "#" + RUN_FIRST, 900)     # the top of the run: the scene before it is still the set one
                        up = pg.evaluate(STATE)
                        pg.evaluate("id => { const r = document.getElementById(id).getBoundingClientRect(); scrollTo(0, scrollY + r.bottom - innerHeight * 0.55); }", RUN_LAST)
                        pg.wait_for_timeout(900)
                        down = pg.evaluate(STATE)
                        pg.screenshot(path=str(args.out / f"{tag}-desktop-leaving-block.png"))
                        pg.evaluate("id => { const r = document.getElementById(id).getBoundingClientRect(); scrollTo(0, scrollY + r.top - innerHeight * 0.6); }", RUN_FIRST)
                        pg.wait_for_timeout(900)
                        back = pg.evaluate(STATE)
                        record(f"{tag} scene set behind the block", up["step"] == "s4-6" and down["step"] == "s5-0" and back["step"] == "s4-6" and not pg.errors,
                               at_block_start=up["step"], at_block_end=down["step"], back_above_block=back["step"], errors=pg.errors)

                    # ---- the figure viewer
                    for label, size in (("desktop", DESK), ("phone", PHONE)):
                        with context(browser, size) as ctx:
                            pg = page(ctx, url + "#f-shared-item-level-error-fig2", 900)
                            y0 = pg.evaluate("scrollY")
                            pg.locator("#f-shared-item-level-error-fig2 .fg-open").click()
                            pg.wait_for_timeout(500)
                            a = pg.evaluate("() => { const d = document.getElementById('fv'), i = document.getElementById('fvImg'); return { open: d.open, nat: i.naturalWidth, shown: Math.round(i.getBoundingClientRect().width), big: d.classList.contains('big'), cap: document.getElementById('fvCap').textContent.length }; }")
                            pg.screenshot(path=str(args.out / f"{tag}-{label}-viewer.png"))
                            pg.locator("#fvImg").click(position={"x": 30, "y": 30}); pg.wait_for_timeout(300)
                            b = pg.evaluate("() => { const d = document.getElementById('fv'), i = document.getElementById('fvImg'), s = document.getElementById('fvStage'); return { big: d.classList.contains('big'), shown: Math.round(i.getBoundingClientRect().width), scrollable: s.scrollWidth > s.clientWidth + 1 }; }")
                            pg.screenshot(path=str(args.out / f"{tag}-{label}-viewer-switched.png"))
                            pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
                            c = pg.evaluate("() => ({ open: document.getElementById('fv').open, focus: document.activeElement.className, y: scrollY })")
                            phone = size[0] < 760
                            ok = (a["open"] and a["nat"] >= 1800 and a["cap"] > 40 and a["big"] == phone and b["big"] != a["big"] and (a["shown"] > size[0] if phone else a["shown"] <= size[0])
                                  and not c["open"] and c["focus"] == "fg-open" and abs(c["y"] - y0) <= 2 and not pg.errors and not ctx.bad)
                            record(f"{tag} viewer {label}", ok, opened=a, switched=b, closed=c, errors=pg.errors, requests=ctx.bad)

                    # ---- without JavaScript
                    with context(browser, PHONE, java_script_enabled=False) as ctx:
                        pg = page(ctx, url + "#" + SHELF)
                        pg.locator(f"#{SHELF} > summary").click(); pg.wait_for_timeout(200)
                        opened = pg.locator(f"#{SHELF}").get_attribute("open") is not None
                        text = pg.locator("#" + BLOCK).inner_text()
                        imgs = pg.locator("#" + BLOCK + " img").count()
                        sized = pg.locator("#" + BLOCK + " img[width][height]").count()
                        canvas = pg.locator("#field").is_visible()
                        pg.screenshot(path=str(args.out / f"{tag}-nojs-phone.png"))
                        record(f"{tag} no-js", opened and len(text) > 4000 and imgs >= 13 and sized == imgs and not canvas and not ctx.bad,
                               opened=opened, text_chars=len(text), images=imgs, images_with_size=sized, canvas_visible=canvas, requests=ctx.bad)

                    # ---- reduced motion
                    with context(browser, DESK, reduced_motion="reduce") as ctx:
                        ctx.add_init_script("(" + COUNT_DRAWS + ")()")
                        pg = page(ctx, url + "#" + FEATURED, 900)
                        pg.wait_for_timeout(3200)
                        pg.evaluate("window.__draws = 0"); pg.wait_for_timeout(1000)
                        st = pg.evaluate(STATE)
                        pg.screenshot(path=str(args.out / f"{tag}-reduced-desktop.png"))
                        record(f"{tag} reduced motion", pg.evaluate("window.__draws") == 0 and st["where"] and abs(pg.evaluate(TOP_OF, FEATURED) - 20) <= 4 and not pg.errors,
                               draws=pg.evaluate("window.__draws"), state=st, errors=pg.errors)

                    # ---- rotation: the phone is turned, turned back, and its bars hide and show
                    for reduced in (False, True):
                        for state in ("caption", "zero-extent", "block", "block-open-card", "scene"):
                            name = f"{tag} rotation {state}{' reduced' if reduced else ''}"
                            first_size = (393, 852) if state == "zero-extent" else PHONE
                            with context(browser, first_size, reduced_motion="reduce" if reduced else "no-preference") as ctx:
                                pg = page(ctx, url, 500)
                                if state in ("caption", "zero-extent"):
                                    g = pg.evaluate("() => { const h = document.getElementById('s0'); return { top: h.getBoundingClientRect().top + scrollY, ex: parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--hx')) || 0 }; }")
                                    pg.mouse.wheel(0, g["top"] + g["ex"]); pg.wait_for_timeout(600)
                                elif state == "block":
                                    pg.evaluate("() => { const e = document.querySelector('#r-consensus .rs-synth p:nth-child(2)'), t = document.querySelector('.top').offsetHeight; scrollTo(0, scrollY + e.getBoundingClientRect().top - t - 30); }")
                                    pg.wait_for_timeout(600)
                                elif state == "block-open-card":
                                    pg.evaluate("() => { const d = document.getElementById('w-okawa-biased-consensus'); d.open = true; }"); pg.wait_for_timeout(300)
                                    pg.evaluate("() => { const e = document.querySelector('#w-okawa-biased-consensus .wb li:nth-child(2)'), t = document.querySelector('.top').offsetHeight; scrollTo(0, scrollY + e.getBoundingClientRect().top - t - 30); }")
                                    pg.wait_for_timeout(600)
                                else:
                                    pg.evaluate("() => { const c = document.getElementById('s6-0'); scrollTo(0, scrollY + c.getBoundingClientRect().top + innerHeight * 0.5); }")
                                    pg.wait_for_timeout(600)
                                first = pg.evaluate(STATE)
                                pg.screenshot(path=str(args.out / f"{name.replace(' ', '-')}-before.png"))
                                seq, ok = [], True
                                for label, (w, h) in (("landscape", LAND), ("portrait", first_size), ("bar-hidden", (first_size[0], first_size[1] + 84)), ("bar-shown", first_size)):
                                    pg.set_viewport_size({"width": w, "height": h}); pg.wait_for_timeout(600)
                                    r = pg.evaluate(STATE); seq.append(dict(view=label, **r))
                                    if state in ("caption", "zero-extent"):
                                        g = pg.evaluate("() => { const h = document.getElementById('s0'), c = document.getElementById('hCap'), s = getComputedStyle(c); return { y: scrollY, top: h.getBoundingClientRect().top + scrollY, ex: parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--hx')) || 0, op: +s.opacity, tabs: c.querySelector('.tabs').getBoundingClientRect().bottom }; }")
                                        # Where the sheet has no excess height its start and its end are one place; it is kept as the start.
                                        want = 1 if state == "caption" else 0
                                        good = abs(g["y"] - g["top"] - want * g["ex"]) < 2 and g["op"] > 0.99 and (state != "caption" or g["tabs"] <= h + 1)
                                        seq[-1]["hero"] = g
                                    elif state in ("block", "block-open-card"):
                                        # the paragraph that began just under the header before the turn still begins there
                                        good = bool(r["mark"]) and r["mark"]["text"] == first["mark"]["text"] and 10 <= r["mark"]["off"] <= 90 and r["where"] == first["where"]
                                    else:
                                        good = r["step"] == "s6-0" and r["where"] == first["where"]
                                    ok = ok and good and not r["overflow"]
                                    if label in ("landscape", "portrait"):
                                        pg.screenshot(path=str(args.out / f"{name.replace(' ', '-')}-{label}.png"))
                                if state == "zero-extent":
                                    ok = ok and seq[1]["hero"]["ex"] == 0 and seq[0]["hero"]["ex"] > 0
                                record(name, ok and not pg.errors and not ctx.bad, first=first, rotations=seq, errors=pg.errors, requests=ctx.bad)

                    # ---- site pages: the language link and the old addresses
                    with context(browser, DESK) as ctx:
                        other = "en" if lang == "ru" else "ru"
                        pg = page(ctx, site[lang].as_uri() + "#" + SHELF, 900)
                        st = pg.evaluate(STATE)
                        href = st["lang"]
                        ok_link = href.endswith(f"/{other}/index.html#{SHELF}")
                        pg.locator("#lang").click(); pg.wait_for_timeout(1200)
                        top = pg.evaluate(TOP_OF, SHELF)
                        ok_land = f"/{other}/index.html" in pg.url and top is not None and abs(top - 20) <= 4 and SHELF in pg.evaluate(STATE)["open"]
                        record(f"{tag} language link from a card", ok_link and ok_land and not pg.errors, href=href, landed=pg.url, top=top, errors=pg.errors, requests=ctx.bad)
                        pg.close()
                        pg = page(ctx, site[lang].as_uri() + "#dec-fork", 900)
                        href = pg.evaluate(STATE)["lang"]
                        pg.locator("#lang").click(); pg.wait_for_timeout(1200)
                        top = pg.evaluate(TOP_OF, "dec-fork")
                        record(f"{tag} language link from a December comparison", href.endswith("#dec-fork") and pg.url.endswith(f"/{other}/index.html#dec-fork") and top is not None and abs(top - 20) <= 4 and not pg.errors,
                               href=href, landed=pg.url, top=top, errors=pg.errors)
                        pg.close()
                        pg = page(ctx, site[lang].as_uri() + "#" + ONLY_SURVEY, 1200)
                        gone = "survey-2026-10-19.html#" + ONLY_SURVEY in pg.url
                        pg.close()
                        pg = page(ctx, site[lang].as_uri() + "#ch04", 1200)
                        gone2 = "survey-2026-10-19.html#ch04" in pg.url
                        pg.close()
                        pg = page(ctx, site[lang].as_uri() + "#" + SHELF_FIG, 900)
                        stays = pg.url.endswith(f"/{lang}/index.html#{SHELF_FIG}") and abs(pg.evaluate(TOP_OF, SHELF_FIG) - 20) <= 4
                        lazy = pg.evaluate("() => [...document.querySelectorAll('.rs img')].every(i => i.loading === 'lazy' && i.getAttribute('src').startsWith('../assets/field/figures/'))")
                        record(f"{tag} site addresses", gone and gone2 and stays and lazy and not ctx.bad, survey_card_forwarded=gone, survey_chapter_forwarded=gone2,
                               own_address_stays=stays, figures_are_lazy_local_files=lazy, requests=ctx.bad)
            finally:
                browser.close()
    shutil.rmtree(tmp, ignore_errors=True)
    bad = [r["name"] for r in rows if not r["ok"]]
    (args.out / "summary.json").write_text(json.dumps(dict(total=len(rows), passed=len(rows) - len(bad), failed=bad), ensure_ascii=False, indent=1))
    print(f"\n{len(rows) - len(bad)} passed, {len(bad)} failed")
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
