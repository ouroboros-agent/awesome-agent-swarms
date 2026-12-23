#!/usr/bin/env python3
"""Where every earlier piece of the survey is in the current Field edition: COVERAGE.md and data/coverage-2026-11.json.

  python scripts/coverage_map.py            # write both files
  python scripts/coverage_map.py --check    # the files are up to date and nothing lacks an address on the page

Five lists are followed, each item to a real address in site/<lang>/index.html (the same ids are in the delivery files):

  the 157 cards of the survey of 19 October 2026   (archive/survey-2026-10-19/content/ru/ch*.md)
  its 52 figures                                    (data/figures.json)
  the 26 records added on 12 November               (updates/2026-11-12/map-catalogue.json)
  the records added on 17 November                  (updates/2026-11-17/additions.json)
  the 42 works of the report of 21 September 2026   (data/provenance/september-report-works.json)

A fate is one of: a card shown as a featured study of a block; a card on a block's shelf; a row in a block's related-work
list; a chart in the dated history part of the scale block; a record of the catalogue and the map only (said with its
reason). An item with no address is an error: the check fails on it.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import catalogue
import field_research as RS

OUT_JSON = os.path.join(ROOT, "data", "coverage-2026-11.json")
OUT_MD = os.path.join(ROOT, "COVERAGE.md")
PAGE = "site/{lang}/index.html"


def read_json(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return json.load(f)


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def archive_cards():
    """Card ids of the frozen survey, in chapter order, with their chapter."""
    d = os.path.join(ROOT, "archive", "survey-2026-10-19", "content", "ru")
    out = []
    for f in sorted(os.listdir(d)):
        if re.fullmatch(r"ch\d\d\.md", f):
            for m in re.finditer(r"^:::(card|short) (\S+)", open(os.path.join(d, f), encoding="utf-8").read(), re.M):
                out.append((m.group(2), f[:-3], m.group(1)))
    return out


def page_index(C):
    """What is where on the page: works, their figures, the related rows (by address) and the charts."""
    works, figs, rows = {}, {}, {}
    ru = RS.cards("ru")
    for b in RS.blocks(C):
        for fw in b.get("works", []):
            works[fw["id"]] = dict(block=b["id"], block_name=b["name"], role="featured study", address="#w-" + fw["id"])
        for g in b.get("shelf", []):
            for wid in g["ids"]:
                works[wid] = dict(block=b["id"], block_name=b["name"], role="shelf: " + RS.plain(g["h3"]).replace("\xa0", " "), address="#w-" + wid)
        for wid in RS.block_works(b):
            for f in ru[wid]["figs"]:
                figs[f[0]] = dict(block=b["id"], address="#" + RS.fig_id(f[0]), where="card " + wid)
        for part in b.get("parts", []):
            if part["type"] == "charts":
                for f in RS.chart_figs("ru"):
                    figs[f[0]] = dict(block=b["id"], address="#" + RS.fig_id(f[0]), where="dated charts of the 3 October snapshot (" + RS.part_id(b, part) + ")")
        pages = b.get("related") or []
        for pg in ([pages] if isinstance(pages, str) else pages):
            # every address in the related-work table: a row may name several works
            m = re.search(r"^:::related[^\n]*\n(.*?)\n:::[ \t]*$", RS._body("ru", pg), re.S | re.M)
            for u in re.findall(r"\((https?://[^)\s]+)\)", m.group(1) if m else ""):
                rows.setdefault(u, dict(block=b["id"], block_name=b["name"], role="row in the related-work list", address="#r-" + b["id"]))
        for part in b.get("parts", []):
            if part["type"] == "table":
                for t, u, who, line in RS.table_rows("ru", part["page"]):
                    rows.setdefault(u, dict(block=b["id"], block_name=b["name"], role="row in the comparison table", address="#" + RS.part_id(b, part)))
    # works named inside a card on the page (a bundle card's constituents, a neighbouring result quoted in the text)
    for wid, c in ru.items():
        if wid in works:
            for u in re.findall(r"\((https?://[^)\s]+)\)", c["body"]):
                rows.setdefault(u, dict(block=works[wid]["block"], block_name=works[wid]["block_name"], role="named in the card " + wid, address="#w-" + wid))
    return works, figs, rows


def build():
    C = read_json("field", "ru.json")
    works, figs, rows = page_index(C)
    cur = {w["id"]: w for w in catalogue.current()}
    by_title = {}
    for w in cur.values():
        by_title.setdefault(norm(w.get("title")), w["id"])
    map_urls = set()
    import build_field as F
    map_urls = {r[5] for r in F.map_rows("en")}

    def fate(wid):
        """The address of a catalogue record on the page: its own card, the bundle card it is a constituent of, or a row
        or a card that names it."""
        if wid in works:
            return dict(works[wid])
        w = cur.get(wid)
        if w and w.get("part_of") in works:
            p = works[w["part_of"]]
            return dict(block=p["block"], block_name=p["block_name"], role="constituent of the card " + w["part_of"], address=p["address"])
        if w and w["urls"]["primary"] in rows:
            return dict(rows[w["urls"]["primary"]])
        aid = (w or {}).get("identifiers", {}).get("arxiv") if w else None
        if aid:
            hit = next((v for u, v in rows.items() if aid in u), None)
            if hit:
                return dict(hit)
        return None

    def record_fate(r):
        f = fate(r["id"])
        if f:
            return f
        why = ("kept for the catalogue only: no result is quoted from it" if r.get("catalogue_only") else None)
        return dict(block=None, role="catalogue and map only" + (": " + why if why else ""), address="CATALOG.md") if why else None

    out = {"note": "Generated by scripts/coverage_map.py. Addresses are fragments of site/<lang>/index.html (the delivery files carry the same ids).", "lists": {}}
    A = []
    for wid, ch, kind in archive_cards():
        A.append(dict(id=wid, chapter=ch, kind=kind, **(fate(wid) or dict(block=None, role=None, address=None))))
    out["lists"]["cards_of_19_october"] = A
    Fg = []
    for f in read_json("data", "figures.json")["figures"]:
        Fg.append(dict(file=f["file"], chapter=f["page"], work=f.get("work_id"), **(figs.get(f["file"]) or dict(block=None, address=None, where=None))))
    out["lists"]["figures_of_19_october"] = Fg
    N12 = [dict(id=r["id"], title=r["title"], on_map=r["urls"]["primary"] in map_urls, **(record_fate(r) or dict(block=None, role=None, address=None)))
           for r in read_json("updates", "2026-11-12", "map-catalogue.json")["added"]]
    out["lists"]["added_12_november"] = N12
    N17 = [dict(id=r["id"], title=r["title"], on_map=r["urls"]["primary"] in map_urls, prehistory=bool(r.get("prehistory")),
                **(record_fate(r) or dict(block=None, role=None, address=None)))
           for r in read_json("updates", "2026-11-17", "additions.json")["added"]]
    out["lists"]["added_17_november"] = N17
    S = []
    alias = read_json("data", "provenance", "september-report-aliases.json") if os.path.exists(os.path.join(ROOT, "data", "provenance", "september-report-aliases.json")) else {}
    by_arxiv = {(x.get("identifiers") or {}).get("arxiv"): i for i, x in cur.items() if (x.get("identifiers") or {}).get("arxiv")}
    by_url = {x["urls"]["primary"]: i for i, x in cur.items()}
    for w in read_json("data", "provenance", "september-report-works.json")["works"]:
        wid = alias.get(w["id"]) or by_arxiv.get(w.get("arxiv")) or by_url.get(w.get("url")) or by_title.get(norm(w["title"]))
        if not wid:      # a title may differ by subtitle or punctuation: match on its first words
            head = " ".join(norm(w["title"]).split()[:6])
            wid = next((i for t, i in by_title.items() if t.startswith(head)), None)
        f = fate(wid) if wid else None
        S.append(dict(id=w["id"], title=w["title"], catalogue_id=wid, **(f or dict(block=None, role=None, address=None))))
    out["lists"]["report_of_21_september"] = S
    return out


def problems(doc):
    errs = []
    L = doc["lists"]
    for name, key in (("cards_of_19_october", "id"), ("figures_of_19_october", "file"), ("added_12_november", "id"), ("added_17_november", "id"),
                      ("report_of_21_september", "id")):
        for x in L[name]:
            if not x.get("address"):
                errs.append(f"{name}: {x[key]} has no address in the current edition")
    if len(L["cards_of_19_october"]) != 157:
        errs.append(f"the frozen survey has {len(L['cards_of_19_october'])} cards, expected 157")
    if len(L["figures_of_19_october"]) != 52:
        errs.append(f"the figure registry has {len(L['figures_of_19_october'])} figures, expected 52")
    if len(L["added_12_november"]) != 26 or len(L["report_of_21_september"]) != 42:
        errs.append("the lists of 12 November (26) or 21 September (42) changed length")
    return errs


def markdown(doc):
    L = doc["lists"]
    cnt = lambda xs, pred: sum(1 for x in xs if pred(x))
    A, Fg, N12, N17, S = (L[k] for k in ("cards_of_19_october", "figures_of_19_october", "added_12_november", "added_17_november", "report_of_21_september"))
    o = ["# Coverage map: where the earlier material is in the edition of 17 November 2026", "",
         "Every card and figure of the survey of 19 October 2026, every record added on 12 and 17 November, and every work of the report of "
         "21 September 2026, each with its address on the Field page. An address is a fragment of `site/ru/index.html` and `site/en/index.html` "
         "(the files in `delivery/` carry the same ids): `#w-…` is a card, `#f-…` a figure, `#r-…` a block. "
         "The frozen survey itself is unchanged in `archive/survey-2026-10-19/`.", "",
         "| List | Items | Featured study | On a shelf | Related-work row | Dated chart | Catalogue and map only | No address |", "|---|---|---|---|---|---|---|---|"]

    def row(name, xs):
        role = lambda x: x.get("role") or ""
        o.append(f"| {name} | {len(xs)} | {cnt(xs, lambda x: role(x) == 'featured study')} | {cnt(xs, lambda x: role(x).startswith('shelf'))} | "
                 f"{cnt(xs, lambda x: role(x).startswith('row'))} | — | {cnt(xs, lambda x: role(x).startswith('catalogue'))} | {cnt(xs, lambda x: not x.get('address'))} |")
    row("Cards of 19 October", A)
    o.append(f"| Figures of 19 October | {len(Fg)} | — | — | — | {cnt(Fg, lambda x: (x.get('where') or '').startswith('dated'))} of them; "
             f"{cnt(Fg, lambda x: (x.get('where') or '').startswith('card'))} in cards | — | {cnt(Fg, lambda x: not x.get('address'))} |")
    row("Added 12 November", N12)
    row("Added 17 November", N17)
    row("Report of 21 September", S)
    o += ["", "## Cards of the survey of 19 October 2026", "", "| Card | Chapter then | Block now | Role | Address |", "|---|---|---|---|---|"]
    o += [f"| `{x['id']}` | {x['chapter']} | {x.get('block') or '—'} | {x.get('role') or '**none**'} | `{x.get('address') or '—'}` |" for x in A]
    o += ["", "## Figures of the survey of 19 October 2026", "", "| File | Chapter then | Where now | Address |", "|---|---|---|---|"]
    o += [f"| `{x['file']}` | {x['chapter']} | {x.get('where') or '**none**'}, block {x.get('block') or '—'} | `{x.get('address') or '—'}` |" for x in Fg]
    for title, xs in (("Records added on 12 November 2026", N12), ("Records added on 17 November 2026", N17)):
        o += ["", f"## {title}", "", "| Record | Block | Role | Address | On the map |", "|---|---|---|---|---|"]
        o += [f"| `{x['id']}`" + (" (prehistory of 2024)" if x.get("prehistory") else "") + f" | {x.get('block') or '—'} | {x.get('role') or '**none**'} | `{x.get('address') or '—'}` | {'yes' if x['on_map'] else 'no'} |" for x in xs]
    o += ["", "## Works of the report of 21 September 2026", "", "| Work in that report | Catalogue record | Block | Role | Address |", "|---|---|---|---|---|"]
    o += [f"| {x['title'][:90]} | `{x.get('catalogue_id') or '—'}` | {x.get('block') or '—'} | {x.get('role') or '**none**'} | `{x.get('address') or '—'}` |" for x in S]
    o += ["", "*Generated by `scripts/coverage_map.py`; the same data is in `data/coverage-2026-11.json`. Do not edit by hand.*", ""]
    return "\n".join(o)


if __name__ == "__main__":
    doc = build()
    errs = problems(doc)
    js = json.dumps(doc, ensure_ascii=False, indent=1) + "\n"
    md = markdown(doc)
    if "--check" in sys.argv:
        stale = [p for p, s in ((OUT_JSON, js), (OUT_MD, md)) if not os.path.exists(p) or open(p, encoding="utf-8").read() != s]
        for e in errs:
            print("FAIL", e)
        for p in stale:
            print("FAIL", os.path.relpath(p, ROOT), "is not up to date: run scripts/coverage_map.py")
        print(f"coverage map: {sum(len(v) for v in doc['lists'].values())} items in {len(doc['lists'])} lists, {len(errs) + len(stale)} problems")
        sys.exit(1 if errs or stale else 0)
    open(OUT_JSON, "w", encoding="utf-8", newline="\n").write(js)
    open(OUT_MD, "w", encoding="utf-8", newline="\n").write(md)
    for e in errs:
        print("FAIL", e)
    print(f"wrote COVERAGE.md and data/coverage-2026-11.json: " + ", ".join(f"{k} {len(v)}" for k, v in doc["lists"].items()) + f"; {len(errs)} without an address")
    sys.exit(1 if errs else 0)
