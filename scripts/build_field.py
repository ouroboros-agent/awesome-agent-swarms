#!/usr/bin/env python3
"""Build the Field edition: one scrolling page per language, a shared canvas renderer and the map of the catalogue.

  python scripts/build_field.py            # site/index.html, site/{ru,en}/index.html and delivery/Swarm-Field-{RU,EN}.html
  python scripts/build_field.py --site     # only the site's pages (scripts/build_site.py calls build() the same way)
  python scripts/build_field.py --out DIR  # the same files into DIR/site and DIR/delivery, to look at them first

Sources:
  field/field.css, field/field.js   the shared page style and canvas renderer (no language text in them)
  field/{ru,en}.json                every visible word of one language: page text, sources, canvas labels, and the
                                    frame of each research block between the scenes ("research", "rui")
  scripts/field_research.py         renders the research blocks: cards from content/, comparisons from
                                    paper/evidence-matrix.json, figures from assets/field/figures/ (see its docstring)
  scripts/december.py               insets(lang, site): the comparisons of 22 December, {research block: its HTML};
                                    field_research.block_html puts each into the block it belongs to
  updates/2026-10-19/catalogue.json the catalogue of 19 October 2026 (288 records), unchanged
  updates/2026-11-12/map-catalogue.json  the 26 records added on 12 November and the map rules
                                    (one point per primary source, theme overrides, English display fields)
  updates/2026-11-17/additions.json the records added on 17 November
  data/scale-2026-11.json           what the number of agents means in each of the catalogue's records (scripts/scale_types.py):
                                    the scale scene draws its teams and its societies
  data/works.json                   the registry of 3 October 2026; its 99 "simultaneous" values (median 7) stay asserted
                                    here as a dated snapshot (scale_snapshot_rows), no longer as the scene's data

Two outputs per language from the same sources. delivery/Swarm-Field-*.html is one self-contained file that works
alone in an empty folder (file://, no server, no network): no link to any other local file, and the figures of the
research blocks are inside it as data. site/<lang>/index.html is the same page inside the repository layout: it adds
a language link that keeps the reader's place and a link to the dated detailed survey
(site/<lang>/survey-2026-10-19.html), and loads the figures lazily from site/assets/field/figures/. Output is
deterministic: the same sources give the same bytes.

site/index.html, the address without a language, is the English page itself with its paths one level up: a reader
starts reading at once, and a crawler or a browser without JavaScript gets the article and a link to the other language.
A reader whose browser prefers Russian, or who chose Russian here before, goes on to ru/ with the same #address.
/en/ and /ru/ never send anyone elsewhere. The site's pages name each other as translations and carry a preview card
(site/assets/field/og.png, drawn by og_png).
"""
import html
import json
import os
import re
import shutil
import statistics
import struct
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import field_research as RS
import scale_types as ST
from december import insets
FIELD = os.path.join(ROOT, "field")
LANGS = ("ru", "en")
SURVEY_PAGE = "survey-2026-10-19.html"       # where scripts/build_site.py writes the detailed survey of 19 October
DELIVERY = {"ru": "Swarm-Field-RU.html", "en": "Swarm-Field-EN.html"}
NB = " "
DOMAIN = "awesome-agent-swarms.ai"           # the site's address; scripts/build_site.py writes it to site/CNAME
BASE = f"https://{DOMAIN}/"
PDF = "paper/swarm-dynamics.pdf"
PAPER = BASE + "paper/"                      # the paper's own page: the one address to link to and to cite
PAPER_TITLE = "On the Dynamics of LLM Agent Swarms: Scaling, Coordination, and Collective Behavior"   # never translated or shortened
OG_IMAGE = "assets/field/og.png"
# The words of the page's own controls; every other word comes from field/<lang>.json and the chapters.
UI = {
    "ru": {"contents": "Содержание", "start": "к началу", "schemes": "Четыре схемы", "new": "декабрь", "watch": "Смотреть, как движется находка",
           "map": lambda n: f"Карта {n} " + ("источника" if n % 10 == 1 and n % 100 != 11 else "источников"),
           "paper": "Наша статья на&nbsp;английском", "report": "Отчёт в&nbsp;PDF&nbsp;(англ.)", "survey": "Подробный обзор от&nbsp;19&nbsp;октября", "other": "English",
           "og_alt": "Находка одного агента расходится по сети: от каждого участника к соседям", "og_locale": "ru_RU"},
    "en": {"contents": "Contents", "start": "to the top", "schemes": "Four schemes", "new": "December", "watch": "Watch a finding travel",
           "map": lambda n: f"Map of {n} sources",
           "paper": "Our paper", "report": "Report in&nbsp;PDF", "survey": "Detailed survey of&nbsp;19&nbsp;October", "other": "Русский",
           "og_alt": "One agent’s finding spreading through a network, from each participant to its neighbours", "og_locale": "en_US"},
}

ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' "
        "fill='%23090b0c'/%3E%3Cg fill='%235fe3b3'%3E%3Ccircle cx='9' cy='9' r='2.6'/%3E%3Ccircle cx='16' cy='9' r='2.6' opacity='.45'/%3E"
        "%3Ccircle cx='23' cy='9' r='2.6' opacity='.45'/%3E%3Ccircle cx='9' cy='16' r='2.6' opacity='.45'/%3E%3Ccircle cx='16' cy='16' r='2.6'/%3E"
        "%3Ccircle cx='23' cy='16' r='2.6' opacity='.45'/%3E%3Ccircle cx='9' cy='23' r='2.6' opacity='.45'/%3E%3Ccircle cx='16' cy='23' r='2.6' "
        "opacity='.45'/%3E%3Ccircle cx='23' cy='23' r='2.6'/%3E%3C/g%3E%3C/svg%3E")
BRAND_SVG = ('<svg viewBox="0 0 18 18" aria-hidden="true"><g fill="#5fe3b3"><circle cx="3" cy="3" r="1.7"/><circle cx="9" cy="3" r="1.7" opacity=".4"/>'
             '<circle cx="15" cy="3" r="1.7" opacity=".4"/><circle cx="3" cy="9" r="1.7" opacity=".4"/><circle cx="9" cy="9" r="1.7"/>'
             '<circle cx="15" cy="9" r="1.7" opacity=".4"/><circle cx="3" cy="15" r="1.7" opacity=".4"/><circle cx="9" cy="15" r="1.7" opacity=".4"/>'
             '<circle cx="15" cy="15" r="1.7"/></g></svg>')
HEAD_JS = ("<script>(function(d){d.classList.add('js');try{if(matchMedia('(prefers-reduced-motion: reduce)').matches)d.classList.add('rm')}"
           "catch(e){}})(document.documentElement);</script>")

# ---------------------------------------------------------------- catalogue -> map rows
MONTHS = {
    "ru": (["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"],
           ["январь", "февраль", "март", "апрель", "май", "июнь", "июль", "август", "сентябрь", "октябрь", "ноябрь", "декабрь"]),
    "en": (["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],) * 2,
}
NO_DATE = {"ru": "дата не указана", "en": "date not given"}
ORGS_MORE = {"ru": " и др.", "en": " and others"}
AUTHORS_MORE = {"ru": " и соавторы", "en": " et al."}
AUTHORS_AND = {"ru": " и ", "en": " and "}
FRESH_FROM = "2026-10-15"
# Where a source was published, read from its address: shown with the authors when a record names no organisation.
PLATFORMS = ((r"lesswrong\.com", "LessWrong"), (r"alignmentforum\.org", "AI Alignment Forum"), (r"substack\.com", "Substack"),
             (r"arxiv\.org", "arXiv"), (r"openreview\.net", "OpenReview"), (r"aclanthology\.org|doi\.org/10\.18653/", "ACL Anthology"),
             (r"doi\.org/10\.1126/sciadv", "Science Advances"), (r"doi\.org/10\.1126/science|science\.org/", "Science"),
             (r"doi\.org/10\.1038/s41467", "Nature Communications"), (r"doi\.org/10\.1038/s42256", "Nature Machine Intelligence"),
             (r"doi\.org/10\.1073/pnas", "PNAS"), (r"doi\.org/10\.1145/", "ACM"), (r"zenodo\.org|doi\.org/10\.5281/", "Zenodo"),
             (r"huggingface\.co", "Hugging Face"))
PARTICLES = {"de", "De", "van", "Van", "von", "Von", "da", "Da", "di", "Di", "del", "Del", "der", "Der", "le", "Le", "la", "La"}
ARXIV_ID = re.compile(r"^(\d{2})(\d{2})\.\d{4,5}$")


def read_json(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return json.load(f)


def date_text(s, lang):
    if not s:
        return NO_DATE[lang]
    p = s.split("-")
    day_names, month_names = MONTHS[lang]
    if len(p) == 3:
        return f"{int(p[2])} {day_names[int(p[1]) - 1]} {p[0]}"
    if len(p) == 2:
        return f"{month_names[int(p[1]) - 1]} {p[0]}"
    return p[0]


def month_index(s):
    """Map column: 0 = January 2025 … 22 = November 2026; -1 = before 2025; -2 = no month known."""
    if not s or len(s) < 7:
        return -2
    y, m = int(s[:4]), int(s[5:7])
    return -1 if y < 2025 else (y - 2025) * 12 + m - 1


def is_fresh(s):
    """First public on or after 15 October 2026; a record known only to a month counts from November 2026."""
    if not s:
        return 0
    if len(s) >= 10:
        return int(s >= FRESH_FROM)
    return int(len(s) == 7 and s >= "2026-11")


def effective_date(rec, rules):
    """The date a map point is placed and labelled by: a checked date from the display rules, else the catalogue date,
    else (or when the catalogue knows only the year) the month of first submission that an arXiv identifier encodes."""
    fix = (rules.get("display") or {}).get(rec["id"], {})
    if fix.get("date_iso"):
        return fix["date_iso"]
    d = rec.get("date_first_public")
    if d and len(d) >= 7:
        return d
    m = ARXIV_ID.match((rec.get("identifiers") or {}).get("arxiv") or "")
    if m and (not d or d == "20" + m.group(1)):
        return f"20{m.group(1)}-{m.group(2)}"
    return d


def flat_orgs(orgs):
    return [x.strip() for e in (orgs or []) for x in e.split(";") if x.strip()]


def platform(url):
    return next((name for pat, name in PLATFORMS if re.search(pat, url or "")), "")


def surname(name):
    t = name.split()
    return " ".join(t[-2:]) if len(t) >= 3 and t[-2] in PARTICLES else (t[-1] if t else "")


def authors_text(rec, lang):
    """Authors as a short byline: one or two surnames, or the first surname and "et al."."""
    a = [x.strip() for x in (rec.get("authors") or []) if x and x.strip()]
    if not a:
        return ""
    more = bool(rec.get("et_al")) or (rec.get("n_authors") or 0) > len(a) or len(a) > 2
    s = [surname(x) for x in a]
    if more:
        return s[0] + AUTHORS_MORE[lang]
    return AUTHORS_AND[lang].join(s)


def who_text(rec, lang, display_en):
    """The tooltip's second line: organisations (first three), else authors with the platform, else the platform."""
    orgs = rec.get("orgs") or []
    if lang == "en" and rec["id"] in display_en.get("orgs", {}):
        orgs = display_en["orgs"][rec["id"]]
    o = flat_orgs(orgs)
    venue = rec.get("venue_note") if rec.get("added_record") else ""
    if o:
        s = ", ".join(o[:3]) + (ORGS_MORE[lang] if len(o) > 3 else "")
    else:
        s = " · ".join(x for x in (authors_text(rec, lang), "" if venue else platform(rec["urls"]["primary"])) if x)
    return " · ".join(x for x in (s, venue) if x)


def title_text(rec, lang, display_en):
    if lang == "en" and rec["id"] in display_en.get("titles", {}):
        return display_en["titles"][rec["id"]]
    return rec.get("title") or re.sub(r"^https?://", "", rec["urls"]["primary"]).rstrip("/")


def display(rec, lang, rules):
    """(title, who, date text, date) of one record as the reader sees it: the display rules of map-catalogue.json
    (language-neutral "title"/"who", per-language "ru"/"en", a checked "date_iso") over the catalogue fields."""
    ov = (rules.get("display") or {}).get(rec["id"], {})
    fix = {k: ov[k] for k in ("title", "who") if k in ov}
    fix.update(ov.get(lang, {}))
    d = effective_date(rec, rules)
    return (fix.get("title") or title_text(rec, lang, rules["display_en"]), fix.get("who") or who_text(rec, lang, rules["display_en"]),
            fix.get("date") or date_text(d, lang), d)


def catalogue_records():
    """The current catalogue: 288 records of 19 October, the 26 added on 12 November, then those added on 17 November;
    and the map rules of 12 November with the display corrections of 17 November laid over their display rules."""
    import catalogue
    base = read_json("updates", "2026-10-19", "catalogue.json")["works"]
    add = read_json("updates", "2026-11-12", "map-catalogue.json")
    added = [dict(r, added_record=True) for r in add["added"] + additions_later()]
    ids = [r["id"] for r in base] + [r["id"] for r in added]
    assert len(ids) == len(set(ids)), "duplicate record ids"
    return base + added, dict(add["map"], display=catalogue.display_rules())


def map_rows(lang):
    """[title, who, date, month column, theme index, url, fresh] for every point of the map."""
    recs, rules = catalogue_records()
    by = {r["id"]: r for r in recs}
    merged = {m["record"] for m in rules["merged"]}
    for m in rules["merged"]:
        assert by[m["record"]]["urls"]["primary"] == by[m["into"]]["urls"]["primary"] == m["url"], m
    rows = []
    for r in recs:
        if r["id"] in merged:
            continue
        if r.get("added_record"):
            ch = r["theme"]
        elif r["id"] in rules["theme_overrides"]:
            ch = rules["theme_overrides"][r["id"]]
        else:
            pages = r.get("source_pages") or (by[r["part_of"]].get("source_pages") if r.get("part_of") else None) or []
            ch = pages[0]
        title, who, when, d = display(r, lang, rules)
        rows.append([title, who, when, month_index(d), int(ch[2:]) - 2, r["urls"]["primary"], is_fresh(d)])
    urls = [x[5] for x in rows]
    assert len(urls) == len(set(urls)), "two map points share a primary URL"
    return rows


def scale_snapshot_rows(lang):
    """History, kept and asserted: the 99 records of the analytic corpus (3 October 2026) that report one population
    size. Their registry class, scale_kind "simultaneous", holds the size a source reports for one run or one system,
    and that system may be a live run, a simulation with surrogate models or a whole platform working on unrelated
    tasks. The scale scene showed these values until 17 November 2026; it now shows the typed sample (scale_rows)."""
    works = read_json("data", "works.json")["works"]
    recs, rules = catalogue_records()
    merged = {m["record"] for m in rules["merged"]}
    by_url = {}
    for r in recs:
        if r["id"] not in merged:
            by_url.setdefault(r["urls"]["primary"], r)
    counts = rules.get("scale_counts") or {}
    out = []
    for w in works:
        c = w.get("corpus") or {}
        n = c.get("agents_max_simultaneous")
        if c.get("scale_kind") == "simultaneous" and isinstance(n, (int, float)):
            rec = by_url.get(w["urls"]["primary"], w)
            title, who, _, _ = display(rec, lang, rules)
            out.append([int(counts.get(w["id"], {}).get("n", n)), title, who, w["urls"]["primary"], w["id"]])
    out.sort(key=lambda x: (x[0], x[1]))
    known = [x[0] for x in out]
    assert len(known) == 99 and statistics.median(known) == 7, (len(known), statistics.median(known))
    assert [sum(1 for x in known if x >= t) for t in (10, 100, 1000, 10000)] == [42, 15, 7, 4]
    return out


def _display_record(wid, recs, rules):
    """The record a reader sees for a work: the catalogue record with the same primary URL that is drawn on the map."""
    merged = {m["record"] for m in rules["merged"]}
    by = {r["id"]: r for r in recs}
    by_url = {}
    for r in recs:
        if r["id"] not in merged:
            by_url.setdefault(r["urls"]["primary"], r)
    rec = by.get(wid) or next(w for w in read_json("data", "works.json")["works"] if w["id"] == wid)
    return by_url.get(rec["urls"]["primary"], rec)


def scale_rows(lang):
    """The scale scene's dots, as of 17 November 2026: every catalogue record with a comparable configuration of
    interacting agents, a team with a joint measured result (type 0) or the population of a social experiment, game or
    market (type 1), by data/scale-2026-11.json. [position, title, who, url, id, type, qualifier, number, upper end],
    sorted by position. The position is the lower end of the number (31 for "more than 30"); the qualifier is "" for an
    exact number, "~", ">", ">=", "pk" (a peak) or "to" (a bound with a known upper end), and the tooltip words it.
    Other kinds of number (platforms, cumulative names, surrogate populations, limits) are not drawn as dots: the
    scale block lists them in its table."""
    assert not ST.problems(), ST.problems()
    recs, rules = catalogue_records()
    out = []
    for k, kind in enumerate(ST.DRAWN):
        for r in ST.sample(kind):
            rec = _display_record(r["id"], recs, rules)
            title, who, _, _ = display(rec, lang, rules)
            q = "" if r["q"] == "=" else "to" if r["q"] == ">=" and r.get("upper") is not None else r["q"]
            out.append([ST.lower(r), title, who, rec["urls"]["primary"], r["id"], k, q, r["n"], r.get("upper") or 0])
    out.sort(key=lambda x: (x[0], x[1]))
    assert len(scale_snapshot_rows(lang)) == 99          # the dated snapshot still computes as it did
    return out


def scale_stats():
    """What the scale scene prints: the median of the teams and the teams that reach each threshold even at the lower end
    of their number; the size of both samples and the median interval of the populations of experiments. The scene
    draws one median line, so the teams' median must be a point (the builder stops if bounds ever make it an interval)."""
    s = ST.stats()
    lo, hi = s["team"]["median"]
    assert lo == hi, f"the teams' median is an interval ({lo}-{hi}): the scale scene and its text need a decision"
    return {"median": lo, "th": [[k, s["team"]["at"][k]["sure"]] for k in ST.THRESHOLDS],
            "n": [s["team"]["n"], s["society"]["n"]], "median2": s["society"]["median"]}


def scale_landmarks(lang):
    """Labelled points of the scale scene that are outside its two samples: [agents, title, who, url, id]."""
    recs, rules = catalogue_records()
    out = []
    for m in ST.doc()["landmarks"]:
        rec = _display_record(m["record"], recs, rules)
        title, who, _, _ = display(rec, lang, rules)
        out.append([m["n"], title, who, rec["urls"]["primary"], m["record"]])
    return out


def additions():
    """The 26 records added on 12 November (updates/2026-11-12/map-catalogue.json), in file order."""
    return read_json("updates", "2026-11-12", "map-catalogue.json")["added"]


def additions_later():
    """The records added on 17 November (updates/2026-11-17/additions.json), in file order."""
    return read_json("updates", "2026-11-17", "additions.json")["added"]


def addition_who(r, lang):
    return who_text(dict(r, added_record=True), lang, {})


def bib_additions(day="2026-11-12"):
    """BibTeX of the records added on one day (updates/<day>/references.bib). Key = record id. Authors as the sources were
    recorded: full names where the record has them, otherwise surnames and "others"; an organisation as corporate author."""
    recs, src, when = ((additions(), "map-catalogue.json", "12 November 2026") if day == "2026-11-12" else
                       (additions_later(), "additions.json", "17 November 2026"))
    out = [f"% Swarm Dynamics: BibTeX of the {len(recs)} records added " + ("for the Field edition, " if day == "2026-11-12" else "on ") + f"{when}.",
           f"% Generated by scripts/build_field.py from updates/{day}/{src}; key = record id.",
           "% Authors as recorded there: full names where known, otherwise surnames with \"others\"; an organisation as corporate author.", ""]
    for r in recs:
        names = list(r.get("authors") or []) + (["others"] if r.get("et_al") else [])
        if not names and r.get("orgs"):
            names = ["{" + o + "}" for o in r["orgs"]]
        d = r["date_first_public"]
        f = [f"  title = {{{r['title']}}}"]
        if names:
            f.append("  author = {" + " and ".join(names) + "}")
        f += [f"  year = {{{d[:4]}}}", f"  url = {{{r['urls']['primary']}}}"]
        note = "; ".join([f"Dated {d}"] + [r[k].rstrip(".") for k in ("venue_note", "date_note") if r.get(k)] + [f"added to the map {when}"])
        f.append("  note = {" + note + "}")
        ids = r.get("identifiers") or {}
        if ids.get("doi"):
            f.append(f"  doi = {{{ids['doi']}}}")
        if ids.get("arxiv"):
            f += [f"  eprint = {{{ids['arxiv']}}}", "  archivePrefix = {arXiv}"]
        out.append(f"@misc{{{r['id']},\n" + ",\n".join(f) + "\n}\n")
    return "\n".join(out)


# ---------------------------------------------------------------- page
def src_html(s):
    if "url" in s:
        return f'<a href="{html.escape(s["url"])}" target="_blank" rel="noopener">{s["title"]}</a>{s["rest"]}'
    return s["text"]


def step_html(sc, st, s, site, extra):
    """One step of a scene. extra: lines added at the end of the card (the legend of the map, the survey link).
    The card's content sits in div.ci: when the text is taller than the space the card has, field.js keeps the box and moves .ci."""
    cls = " " + s["cls"] if s.get("cls") else ""
    sid = f' id="s{sc}-{st}"'
    out = [f'  <div class="step{cls}"{sid} data-sc="{sc}" data-st="{st}"><div class="card"><div class="ci">']
    if "kick" in s:
        out.append(f'    <p class="kick"><i>{sc:02d}</i>{s["kick"]}</p>')
    if "h2" in s:
        out.append(f'    <h2>{s["h2"]}</h2>')
    for p in s.get("p", []):
        out.append(f'    <p style="margin-top:20px">{p}</p>' if s.get("cls") == "long" else f"    <p>{p}</p>")
    for x in s.get("src", []):
        out.append(f'    <p class="src">{src_html(x)}</p>')
    if "qs" in s:
        out.append('    <ol class="qs">')
        out += [f"      <li>{q}</li>" for q in s["qs"]]
        out.append("    </ol>")
    if "sign" in s:
        out.append(f'    <p class="sign">{s["sign"]}</p>')
    out += extra
    out.append("  </div></div></div>")
    return out


def legend_html(labels, rows):
    """The map legend as plain HTML, so the themes and their counts read without JavaScript; the script redraws it."""
    th = [0] * len(labels["themes"])
    for r in rows:
        th[r[4]] += 1
    items = [f"<li><i></i><span>{t}</span><em>{n}</em></li>" for t, n in zip(labels["themes"], th)]
    items.append(f'<li class="fresh"><i></i><span>{labels["freshLegend"]}</span><em>{sum(r[6] for r in rows)}</em></li>')
    return "".join(items)


def unbroken(s):
    """A heading's hyphenated words stay on one line: «LLM-агентов», not «LLM-» at the end of one line and the rest on the next."""
    return s if "<" in s else re.sub(r"\S+-\S+", lambda m: f'<span class="nb">{m.group(0)}</span>', s)


def names_whole(s):
    """The name of a model stays on one line in the text of the entry: «GPT-6.2», not «GPT-» and «6.2» on the next."""
    return re.sub(r"<[^>]*>|\b[A-Za-z][\w.]*-\d+(?:\.\d+)*\w*", lambda m: m.group(0) if m.group(0)[0] == "<" else f'<span class="nb">{m.group(0)}</span>', s)


# The schemes of the entry with a finding under way, for each kind of field_research.route_html: what lights up and when, in
# seconds of the loop (an agent by its point, "box" for the place where records or answers are kept), and the hops: from, to, the
# second at which a hop sets out, the bend of its line if it has one. An answer of a separate attempt reaches only the one who
# picks; a coordinator passes the finding on; a direct message arrives at once; a chain needs three hops; a record waits.
HOPS = {"select": ([((17, 10), 0.1), ((17, 30), 0.6), ((17, 50), 1.1), ("box", 3.4)],
                   [((17, 10), (94, 27), 2.4, (63, 10)), ((17, 30), (94, 30), 2.4), ((17, 50), (94, 33), 2.4, (63, 50))]),
        "hub": ([((14, 30), 0.1), ((62, 30), 1.6), ((114, 10), 3.2), ((114, 50), 3.2)],
                [((14, 30), (62, 30), 0.6), ((62, 30), (114, 10), 2.2), ((62, 30), (114, 50), 2.2)]),
        "peer": ([((20, 46), 0.1), ((63, 11), 1.6), ((106, 46), 1.6)], [((20, 46), (63, 11), 0.6), ((20, 46), (106, 46), 0.6)]),
        "local": ([((12, 44), 0.1), ((48, 19), 1.6), ((82, 43), 3.0), ((116, 17), 4.4)],
                  [((12, 44), (48, 19), 0.6), ((48, 19), (82, 43), 2.0), ((82, 43), (116, 17), 3.4)]),
        "store": ([((16, 16), 0.1), ("box", 1.6), ((114, 30), 4.6)], [((16, 16), (52, 30), 0.6), ((76, 30), (114, 30), 3.6)])}


def live_route(route, nth):
    """A scheme of the entry, with the finding drawn on top of it (moved by field.css; nothing moves under reduced motion).
    Each scheme starts a little after the one above it."""
    svg, (lit, hops) = RS.route_html(route), HOPS.get(route[0], ([], []))
    dots = {(int(x), int(y)): r for x, y, r in re.findall(r'<circle cx="(\d+)" cy="(\d+)" r="(\d+)"/>', svg)}
    box = re.search(r"<rect ([^>]*)/>", svg)
    out, at = [], lambda s: f"animation-delay:{s + 0.25 * nth:g}s"
    for p, s in lit:
        assert p in dots or (p == "box" and box), f"scheme {route[0]}: {p} is not a point of field_research.route_html any more"
        shape = f"rect {box.group(1)}" if p == "box" else f'circle cx="{p[0]}" cy="{p[1]}" r="{dots[p]}"'
        out.append(f'<{shape} class="lit" style="{at(s)}"/>')
    for a, b, s, *bend in hops:
        m = bend[0] if bend else ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        xy = "".join(f"--x{k}:{x:g}px;--y{k}:{y:g}px;" for k, (x, y) in enumerate((a, m, b)))
        out.append(f'<path class="hop" d="M0-4 4 0 0 4-4 0Z" style="{xy}{at(s)}"/>')
    return svg.replace("</svg>", "".join(out) + "</svg>", 1)


def december_rows(main):
    """The December comparisons that have a heading and an address, read from the finished page: {block: [(id, heading)]}.
    A section of them is <section class="dec" id="…"> inside a research block; its parts may have addresses of their own."""
    out, at, head = {}, None, re.compile(r"<h[2-4]\b[^>]*>(.*?)</h[2-4]>", re.S)
    for m in re.finditer(r"<section\b([^>]*)>", main):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
        cls = a.get("class", "").split()
        if "rs" in cls:
            at = a["id"]
        if "dec" not in cls:
            continue
        body = main[m.end():main.index("</section>", m.end())].split('id="dec-register"')[0]      # the list of sources is not a comparison
        rows = out.setdefault(at, [])
        for ident, start in [(a["id"], 0)] + [(q.group(1), q.end()) for q in re.finditer(r'<(?:div|article)\b[^>]*\sid="(dec-(?!source-)[^"]+)"[^>]*>', body)]:
            h = head.search(body, start)
            name = re.sub(r"<[^>]+>", "", h.group(1)) if h else ""
            if name and name not in [r[1] for r in rows]:
                rows.append((ident, name))
    return out


def contents_html(lang, C, site, main, up, own, n_works):
    """The contents: one native <details> in the header, closed until it is asked for. It names every chapter in reading order,
    the scenes with the questions of the research that follows them and what December added to it, then the sources and the
    report. #where, the place the reader is at (field.js), is part of its handle: on a phone it stands there instead of the
    word."""
    U, names, new = UI[lang], C["labels"]["names"], december_rows(main)
    keep = lambda s: re.sub(r"(?<!\w)([А-Яа-яЁё]{1,2}) (?=\w)", r"\1&nbsp;", s)  # a short Russian word stays with the next one
    link = lambda href, text: f'<li><a href="{href}">{keep(text)}</a></li>'

    def row(href, name, num="", subs=(), note=""):
        note = f"<span>{keep(note)}</span>" if note else ""
        inner = "".join(link("#" + i, h) for i, h in subs)
        return f'<li><a href="{href}"><i>{num}</i><b>{name}</b>{note}</a>' + (f"<ul>{inner}</ul>" if inner else "") + "</li>"

    rows = [row("#s0", U["schemes"], note=C["hero"]["h2"])]
    for scene in C["scenes"]:
        n, subs = scene["id"], []
        for b in RS.blocks(C):
            if b["after"] == n:
                subs += [("r-" + b["id"], b["h2"])] + [(i, f'{h}&ensp;<small>{U["new"]}</small>') for i, h in new.get("r-" + b["id"], [])]
        rows.append(row(f"#s{n}", names[n], n, subs, "" if subs else next(s["h2"] for s in scene["steps"] if "h2" in s)))
    register = re.search(r'<details\b[^>]*\sid="dec-register"[^>]*>\s*<summary[^>]*>(.*?)</summary>', main, re.S)
    more = [link("#s6", U["map"](n_works))]
    if register:
        more.append(link("#dec-register", re.sub(r"<[^>]+>", "", register.group(1))))
    more.append(link((up if site else BASE) + PDF, U["report"]))
    if site:
        more.append(link(own + SURVEY_PAGE, U["survey"]))
    return (f'  <details class="toc" id="toc"><summary><span class="where" id="where"></span><span class="toc-w">{U["contents"]}</span></summary>\n'
            f'  <nav aria-label="{U["contents"]}"><ol>\n' + "\n".join(rows) + "\n  </ol><ul class=\"toc-more\">" + "".join(more) + "</ul></nav></details>")


def head_links(lang, C):
    """What a search engine and a preview need: the page's own address, its translation and its card."""
    U, e = UI[lang], lambda s: html.escape(html.unescape(s), quote=True)
    alt = "".join(f'<link rel="alternate" hreflang="{l}" href="{BASE}{p}">' for l, p in (("en", "en/"), ("ru", "ru/"), ("x-default", "en/")))
    og = [("og:type", "article"), ("og:site_name", C["brand"]), ("og:title", C["title"]), ("og:description", C["description"]),
          ("og:url", f"{BASE}{lang}/"), ("og:image", BASE + OG_IMAGE), ("og:image:type", "image/png"), ("og:image:width", "1200"),
          ("og:image:height", "630"), ("og:image:alt", U["og_alt"]), ("og:locale", U["og_locale"]),
          ("og:locale:alternate", UI["en" if lang == "ru" else "ru"]["og_locale"])]
    return [f'<link rel="canonical" href="{BASE}{lang}/">', alt] + [f'<meta property="{k}" content="{e(v)}">' for k, v in og] + \
           ['<meta name="twitter:card" content="summary_large_image">']


# The address without a language: a choice made here before, else the first of the browser's languages this site speaks.
# English stays on this page; Russian goes on with the same #address, unseen until the other page answers (or 4 seconds).
ROOT_JS = ("var l='';try{l=localStorage.getItem('field-lang')||''}catch(e){}"
           "if(l!=='ru'&&l!=='en'){l=(navigator.languages||[navigator.language||'']).map(function(x){return String(x).slice(0,2).toLowerCase()})"
           ".filter(function(x){return x==='ru'||x==='en'})[0]}"
           "if(l==='ru'){var d=document.documentElement;d.style.visibility='hidden';setTimeout(function(){d.style.visibility=''},4000);"
           "location.replace('ru/'+(location.protocol==='file:'?'index.html':'')+location.search+location.hash);return}")


def page(lang, site=False, root=False):
    """One page. root: the same page for the site's own address, one level above the language folders."""
    assert site or not root
    C = read_json("field", f"{lang}.json")
    U, up, own = UI[lang], "" if root else "../", f"{lang}/" if root else ""
    css = open(os.path.join(FIELD, "field.css"), encoding="utf-8").read()
    js = open(os.path.join(FIELD, "field.js"), encoding="utf-8").read()
    rows, new = map_rows(lang), insets(lang, site)
    assert set(new) <= {b["id"] for b in RS.blocks(C)}, f"december.insets: no research block {sorted(set(new) - {b['id'] for b in RS.blocks(C)})}"
    H, I = C["hero"], C["intro"]
    other = "en" if lang == "ru" else "ru"
    lines = ['<section class="intro" aria-labelledby="intro-title">',
             '  <p class="eyebrow">' + " · ".join(f'<span class="nb">{x}</span>' for x in I["eyebrow"].split(" · ")) + "</p>",      # breaks only between its parts
             '<div class="intro-grid">', '<div>',
             f'  <h1 id="intro-title">{unbroken(I["h1"])}</h1>', f'  <p class="lead">{I["lead"]}</p>',
             f'  <p class="entry"><a href="#s0">{U["watch"]}</a> <a href="#s6">{U["map"](len(rows))}</a></p>',
             f'  <p class="paper">{U["paper"]}: <a href="{PAPER}" hreflang="en" lang="en">{PAPER_TITLE}</a> · <a class="nb" href="{(up if site else BASE) + PDF}">PDF</a></p>',
             '<div class="topology-strip">', *[live_route(route, k) for k, route in enumerate(I["topologies"])], '</div></div>', '<div class="intro-text">']
    lines += [f'  <p>{names_whole(p)}</p>' for p in I["p"]]
    lines += [f'<p class="intro-bridge">{I["bridge"]}</p>', '</div></div></section>',
              '<section class="hero" id="s0">', '  <div class="pin" id="pin">', '    <div class="h-copy" id="hCopy">',
              f'      <p class="eyebrow">{H["eyebrow"]}</p>', f'      <h2>{H["h2"]}</h2>', f'      <p class="lead">{H["lead"]}</p>', "    </div>",
              '    <div class="cue" id="cue" aria-hidden="true"></div>', '    <div class="h-cap" id="hCap">',
              f'      <div class="tabs" role="tablist" aria-label="{H["tabs_label"]}">']
    for k, m in enumerate(H["modes"]):
        on, sel = (" on", "true") if k == 0 else ("", "false")
        lines.append(f'        <button class="tab{on}" role="tab" aria-selected="{sel}" data-m="{k}"><i>{k + 1}</i><span class="nm">{m["name"]}</span><span class="pb"></span></button>')
    lines += ["      </div>", '      <div class="modes">']
    for k, m in enumerate(H["modes"]):
        lines += [f'        <div class="mode{" on" if k == 0 else ""}">', f'          <p class="mech">{m["mech"]}</p>',
                  f'          <div class="mr"><p class="meas">{m["meas"]}</p>']
        lines += [f'          <p class="src">{src_html(x)}</p></div>' if i == len(m["src"]) - 1 else f'          <p class="src">{src_html(x)}</p>'
                  for i, x in enumerate(m["src"])]
        lines.append("        </div>")
    A = H["aside"]
    lines += ["      </div>", "    </div>", '    <div class="h-a" id="hA"><div class="ci">', f'      <h2>{A["h2"]}</h2>']
    lines += [f"      <p>{p}</p>" if i == 0 else f'      <p style="margin-top:12px">{p}</p>' for i, p in enumerate(A["p"])]
    lines += [f'      <p class="src"><a href="#w-worse-together">{A["link"]} ↓</a></p>']
    lines += [f'      <p class="src">{src_html(x)}</p>' for x in A["src"]]
    lines += ["    </div></div>", "  </div>"]
    lines.append('  <div class="mark" id="s0-1" aria-hidden="true"></div>')
    lines.append("</section>")
    for scene in C["scenes"]:
        sc = scene["id"]
        lines += ["", f'<section class="scene" id="s{sc}">']
        for st, s in enumerate(scene["steps"]):
            extra = []
            if s.get("cls") == "long":
                extra.append(f'    <ul class="legend" id="legend">{legend_html(C["labels"], rows)}</ul>')
            if s.get("cls") == "fin" and site:
                extra.append(f'    <p class="more"><a href="{own}{SURVEY_PAGE}">{C["site"]["survey"]}</a></p>')
                extra.append(f'    <p class="more"><a href="{PAPER}">{C["site"]["paper"]}</a></p>')
            lines += step_html(sc, st, s, site, extra)
        if sc == 7:
            lines.append('  <div class="end"></div>')
        lines.append("</section>")
        for b in RS.blocks(C):
            if b["after"] == sc:
                lines += [""] + RS.block_html(lang, b, C, site, inset=new.get(b["id"], ""))
    main = "\n".join(lines)
    # A figure that has not loaded yet keeps the place it will take (field.css): nothing below it moves when it arrives.
    main = re.sub(r'(<img src="[^"]*" width="(\d+)" height="(\d+)")', r'\1 style="--w:\2;--h:\3"', main)
    # A link that leaves the site opens in a tab of its own: the reader's place in the article stays where it was.
    main = re.sub(r'<a (?![^>]*\btarget=)([^>]*\bhref="(?!' + re.escape(BASE) + r')https?://[^"]*"[^>]*)>', r'<a \1 target="_blank" rel="noopener">', main)
    if root:           # one level up: the same files from the site's own address
        main = re.sub(r'((?:href|src)=")\.\./', r"\1", main)
        main = main.replace(f'href="{SURVEY_PAGE}', f'href="{own}{SURVEY_PAGE}')
    # The December comparisons bring their own style; it belongs in the head, once, after the page's.
    styles = list(dict.fromkeys(re.findall(r"<style>(.*?)</style>\n?", main, re.S)))
    main = re.sub(r"<style>.*?</style>\n?", "", main, flags=re.S)
    head = ["<!DOCTYPE html>", f'<html lang="{lang}">', "<head>", '<meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
            f"<title>{C['title']}</title>", f'<meta name="description" content="{C["description"]}">',
            '<meta name="theme-color" content="#090b0c">', '<meta name="color-scheme" content="dark">', f'<link rel="icon" href="{ICON}">']
    if site:
        head += head_links(lang, C)
        # An address of the single page of 19 October (index.html#ch04, #atlas, #w-…) still lands on that survey, unless
        # this page has it: its scenes, the blocks, works and figures of its research blocks, the December comparisons.
        here = json.dumps({i: 1 for i in RS.local_ids(C) + re.findall(r'\sid="(december|dec-[^"]+)"', main)}, separators=(",", ":"))
        head.append("<script>(function(h){" + (ROOT_JS if root else "") + "var m=" + here + ";try{h=decodeURIComponent(h)}catch(e){}"
                    "if(h.length>1&&!/^#s[0-7](-[0-9]+)?$/.test(h)&&!m[h.slice(1)])location.replace(" + json.dumps(own + SURVEY_PAGE) + "+location.hash)})(location.hash);</script>")
    head += [HEAD_JS, "<style>", css + "".join(styles) + "</style>", "</head>", "<body>",
             '<canvas id="field" aria-hidden="true"></canvas>', '<div class="prog" id="prog"></div>', '<header class="top">',
             f'  <a class="brand" href="#" aria-label="{C["brand"]}: {U["start"]}">{BRAND_SVG}<span>{C["brand"]}</span></a>',
             contents_html(lang, C, site, main, up, own, len(rows))]
    if site:
        S = C["site"]
        head.append(f'  <a class="lang" id="lang" href="{up}{other}/index.html" hreflang="{other}" lang="{other}" aria-label="{S["lang_title"]}">'
                    f'<span>{U["other"]}</span><b>{S["lang"]}</b></a>')
    lines = head + ["</header>", "", "<main>", main]
    data = {"L": C["labels"], "works": rows, "scale": scale_rows(lang), "scaleLm": scale_landmarks(lang), "scaleStats": scale_stats()}
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    lines += ["</main>", ""]
    if RS.blocks(C):
        U = C["rui"]
        lines += [f'<dialog class="fv" id="fv" aria-label="{html.escape(U["fig_of"])}"><div class="fv-bar"><p id="fvCap"></p>'
                  f'<button type="button" id="fvZoom" aria-label="{html.escape(U["zoom_size"])}" aria-pressed="false">⊕</button>'
                  f'<button type="button" id="fvClose" aria-label="{html.escape(U["close"])}">×</button></div>'
                  '<div class="fv-stage" id="fvStage" tabindex="0"><img id="fvImg" alt=""></div></dialog>', ""]
    lines += [f'<div class="tip" id="tip" role="status"><div class="t"></div><div class="m"></div><div class="th"><i></i><span></span></div><a target="_blank" rel="noopener">{C["tip_open"]}</a></div>',
              "", f'<script id="data" type="application/json">{blob}</script>', "<script>", js.rstrip("\n"), "</script>", "</body>", "</html>", ""]
    return "\n".join(lines)


def og_png(w=1200, h=630, pitch=30, seed=7):
    """The picture of a shared link: a field of agents, a finding made by one of them, and the tree of who heard it from whom.
    Each link passes the finding on after a random time (seeded, so the picture is always the same); the ones it has just
    reached are the brightest. No text: both languages use it. Drawn here so that the picture needs no browser and no library."""
    import heapq
    import random
    rng = random.Random(seed)
    cols, rows = w // pitch, h // pitch
    x0, y0 = (w - (cols - 1) * pitch) / 2, (h - (rows - 1) * pitch) / 2
    at = lambda c: (x0 + c[0] * pitch, y0 + c[1] * pitch)
    start, seen, parent, heap = (cols * 9 // 25, rows // 2), {}, {}, []
    heapq.heappush(heap, (0.0, 0, start, None))
    n = 0
    while heap:                                  # first-passage times over the grid: the earliest news wins
        time, _, cell, src = heapq.heappop(heap)
        if cell in seen:
            continue
        seen[cell], parent[cell] = time, src
        for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nxt = (cell[0] + dc, cell[1] + dr)
            if 0 <= nxt[0] < cols and 0 <= nxt[1] < rows and nxt not in seen:
                n += 1
                heapq.heappush(heap, (time + rng.expovariate(1.0) ** 1.35 + 0.05, n, nxt, cell))
    until = sorted(seen.values())[int(len(seen) * 0.36)]
    bg, ink, em, mint = (9, 11, 12), (238, 242, 239), (95, 227, 179), (226, 255, 243)
    buf = [float(v) for v in bg] * (w * h)

    def mix(x, y, c, a):
        i = (y * w + x) * 3
        for k in range(3):
            buf[i + k] += (c[k] - buf[i + k]) * a

    def disc(x, y, r, c, a, soft=0.0):
        """A disc with an antialiased edge; soft > 0: a glow that fades from the centre to r."""
        for yy in range(max(0, int(y - r - 1)), min(h, int(y + r + 2))):
            for xx in range(max(0, int(x - r - 1)), min(w, int(x + r + 2))):
                d = ((xx + .5 - x) ** 2 + (yy + .5 - y) ** 2) ** .5
                v = max(0.0, 1 - d / r) ** 2 if soft else min(1.0, max(0.0, r + .5 - d))
                if v > 0:
                    mix(xx, yy, c, a * v)

    def line(p, q, c, a, half):
        """A straight horizontal or vertical link."""
        (xa, ya), (xb, yb) = sorted((p, q))
        for yy in range(int(min(ya, yb) - half - 1), int(max(ya, yb) + half + 2)):
            for xx in range(int(xa - half - 1), int(xb + half + 2)):
                dx, dy = max(xa - xx - .5, 0, xx + .5 - xb), max(min(ya, yb) - yy - .5, 0, yy + .5 - max(ya, yb))
                v = min(1.0, max(0.0, half + .5 - (dx * dx + dy * dy) ** .5))
                if v > 0 and 0 <= xx < w and 0 <= yy < h:
                    mix(xx, yy, c, a * v)

    disc(*at(start), 210, em, 0.2, soft=1)
    fresh = lambda cell: 0.0 if seen[cell] > until else 0.22 + 0.78 * (seen[cell] / until) ** 2.2
    for cell in sorted(seen):
        if parent[cell] and seen[cell] <= until:
            line(at(parent[cell]), at(cell), em, 0.2 + 0.45 * fresh(cell), 1.0)
    for cell in sorted(seen):
        f = fresh(cell)
        if f > 0.9:
            disc(*at(cell), 18, em, 0.3, soft=1)
        disc(*at(cell), 3.75 + 2.0 * f, em if f else ink, 0.4 + 0.6 * f if f else 0.2)
    disc(*at(start), 60, em, 0.55, soft=1)
    cx, cy = at(start)
    for yy in range(int(cy - 14), int(cy + 15)):          # the finding itself: a diamond, as everywhere on the page
        for xx in range(int(cx - 14), int(cx + 15)):
            v = min(1.0, max(0.0, 11.5 - (abs(xx + .5 - cx) + abs(yy + .5 - cy))))
            if v > 0:
                mix(xx, yy, mint, v)
    raw = b"".join(b"\0" + bytes(min(255, max(0, int(v + .5))) for v in buf[y * w * 3:(y + 1) * w * 3]) for y in range(h))
    chunk = lambda tag, data: struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">2I5B", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def build(site_dir=None, delivery_dir=None):
    written = []
    if site_dir:
        import december_catalog
        date = '2026-12-22'
        for rel in ('evidence.json', 'search.json', 'references.bib', 'charts/smat_sensitivity.csv', 'charts/hiddenbench_effects.csv'):
            dst = os.path.join(site_dir, 'data', date, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if rel == 'references.bib':
                with open(dst, 'w', encoding='utf-8', newline='\n') as out:
                    out.write(december_catalog.bibtex())
            else:
                shutil.copyfile(os.path.join(ROOT, 'updates', date, rel), dst)
            written.append(os.path.relpath(dst, ROOT))
        os.makedirs(os.path.join(site_dir, "data"), exist_ok=True)
        for name, text in (("map-catalogue-2026-11-12.json", open(os.path.join(ROOT, "updates", "2026-11-12", "map-catalogue.json"), encoding="utf-8").read()),
                           ("references-2026-11-12.bib", bib_additions()),
                           ("additions-2026-11-17.json", open(os.path.join(ROOT, "updates", "2026-11-17", "additions.json"), encoding="utf-8").read()),
                           ("display-corrections-2026-11-17.json", open(os.path.join(ROOT, "updates", "2026-11-17", "display-corrections.json"), encoding="utf-8").read()),
                           ("references-2026-11-17.bib", bib_additions("2026-11-17")),
                           ("scale-2026-11.json", open(os.path.join(ROOT, "data", "scale-2026-11.json"), encoding="utf-8").read()),
                           ("scale-2026-11-summary.json", ST.summary_text()),
                           ("scale-2026-11.md", ST.markdown())):
            with open(os.path.join(site_dir, "data", name), "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            written.append(os.path.relpath(os.path.join(site_dir, "data", name), ROOT))
    if site_dir:
        for file in RS.used_figures():
            d = RS.derivatives()[file]
            dst = os.path.join(site_dir, d["file"])
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(os.path.join(ROOT, d["file"]), dst)
            written.append(os.path.relpath(dst, ROOT))
    if site_dir:
        for rel, data in ((OG_IMAGE, og_png()), ("index.html", page("en", site=True, root=True).encode("utf-8"))):
            p = os.path.join(site_dir, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f:
                f.write(data)
            written.append(os.path.relpath(p, ROOT))
    for lang in LANGS:
        if site_dir:
            os.makedirs(os.path.join(site_dir, lang), exist_ok=True)
            p = os.path.join(site_dir, lang, "index.html")
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(page(lang, site=True))
            written.append(os.path.relpath(p, ROOT))
        if delivery_dir:
            os.makedirs(delivery_dir, exist_ok=True)
            p = os.path.join(delivery_dir, DELIVERY[lang])
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(page(lang, site=False))
            written.append(os.path.relpath(p, ROOT))
    return written


if __name__ == "__main__":
    if "--bib" in sys.argv:          # refresh updates/<day>/references.bib from the records added that day
        for day in ("2026-11-12", "2026-11-17"):
            with open(os.path.join(ROOT, "updates", day, "references.bib"), "w", encoding="utf-8", newline="\n") as f:
                f.write(bib_additions(day))
            print(f"wrote updates/{day}/references.bib")
        sys.exit(0)
    site_only = "--site" in sys.argv
    to = os.path.abspath(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else ROOT
    out = build(os.path.join(to, "site"), None if site_only else os.path.join(to, "delivery"))
    for p in out:
        print("wrote", p, os.path.getsize(os.path.join(ROOT, p)), "bytes")
