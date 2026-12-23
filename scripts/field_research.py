#!/usr/bin/env python3
"""Research blocks of the Field page: ordinary opaque passages of text between the pinned scenes.

A block states a thesis, sets two to four named studies side by side (the title first and linked, then who, when and
what kind of source, the result, and the conditions of the comparison), shows the original figure, and keeps the other
works on the question as rows that open into their full cards. scripts/build_field.py calls block_html() and puts each
block after the scene its "after" names; several blocks after one scene keep their order in the list. Every card of
content/ sits in exactly one block, so a link between cards stays on the page.

A block may also carry generated parts ("parts"): the typed table of what the number of agents means
(data/scale-2026-11.json), the chronicle (the timeline of content/<lang>/ch02.md) and the six charts of the 3 October
snapshot (the figures of content/<lang>/ch01.md), each under an address of its own.

Where each part comes from (one home per fact):
  field/{ru,en}.json   "research": the editorial frame of a block (thesis, connecting paragraphs, which works, the
                       groups of the shelf) and "rui", the block's interface words;
  content/<lang>/*.md  the cards: the lead line is the result shown at once, the body is what opens (the current
                       content/, not the Markdown frozen with the survey of 19 October);
  paper/evidence-matrix.json   the comparison of a featured study, in its "reader" object (records and pending_records);
  scripts/catalogue.py current()   title, organisations, date and address of every work;
  data/figures.json, data/figures-2026-11.json   where a figure came from and its rights;
  data/field-figures.json   the derivative of each figure that the page shows (scripts/build_field_figures.py).
"""
import base64
import html
import json
import os
import re

import catalogue

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "content")
NB = " "
SURVEY_PAGE = "survey-2026-10-19.html"
MONTHS = {"ru": ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"],
          "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]}
MONTHS_NOM = {"ru": ["январь", "февраль", "март", "апрель", "май", "июнь", "июль", "август", "сентябрь", "октябрь", "ноябрь", "декабрь"],
              "en": MONTHS["en"]}
KIND = {"ru": {"preprint": "препринт", "journal_or_conference": "статья", "workshop": "воркшоп", "lab_blog": "отчёт лаборатории",
               "system_card": "системная карта", "incident_report": "разбор инцидента", "essay": "эссе", "dataset": "датасет", "news": "новость",
               "web": "страница проекта"},
        "en": {"preprint": "preprint", "journal_or_conference": "paper", "workshop": "workshop paper", "lab_blog": "lab report",
               "system_card": "system card", "incident_report": "incident report", "essay": "essay", "dataset": "dataset", "news": "news",
               "web": "project page"}}
READER_FIELDS = ("models", "task", "aggregator", "baseline", "budget", "unknown")     # the first block's comparison
SETUP_FIELDS = ("models", "task", "setup", "baseline", "budget", "unknown")           # the other blocks: how the group was set up


def fields_of(b):
    """The six fields of a block's comparisons: "aggregator" where answers are pooled, "setup" elsewhere."""
    return tuple(b.get("fields") or READER_FIELDS)


def read_json(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return json.load(f)


def esc(s):
    return html.escape(str(s or ""), quote=True)


def plain(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or ""))


# ---------------------------------------------------------------- content: cards and related rows
def _pages(lang):
    d = os.path.join(CONTENT, lang)
    return sorted(f[:-3] for f in os.listdir(d) if re.fullmatch(r"ch\d\d\.md", f))


def _body(lang, page):
    text = open(os.path.join(CONTENT, lang, page + ".md"), encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    return text[m.end():] if m else text


_CARDS = {}


def cards(lang):
    """id -> {kind, page, lead, body, figs: [(file, caption, credit)]} for every card of the current content/."""
    if lang in _CARDS:
        return _CARDS[lang]
    out = {}
    for page in _pages(lang):
        for m in re.finditer(r"^:::(card|short) (\S+)[^\n]*\n(.*?)\n:::[ \t]*$", _body(lang, page), re.S | re.M):
            kind, wid, inner = m.group(1), m.group(2), m.group(3)
            lead, body, figs = "", [], []
            for line in inner.split("\n"):
                if line.startswith("lead:") and not lead and not body:
                    lead = line[5:].strip()
                elif line.strip().startswith("!fig "):
                    parts = [x.strip() for x in line.strip()[5:].split("|")]
                    figs.append((parts[0], parts[1] if len(parts) > 1 else "", parts[2] if len(parts) > 2 else ""))
                else:
                    body.append(line)
            assert wid not in out, f"card {wid} appears twice in content/{lang}"
            out[wid] = dict(kind=kind, page=page, lead=lead, body="\n".join(body).strip(), figs=figs)
    # A figure that a chapter shows outside any card belongs to a work all the same (data/figures.json names it): on the
    # Field page it is shown with that work's card.
    reg = figure_registry()
    for page in _pages(lang):
        loose = re.sub(r"^:::\w[^\n]*\n.*?\n:::[ \t]*$", "", _body(lang, page), flags=re.S | re.M)
        for line in loose.split("\n"):
            if line.startswith("!fig ") and not line.startswith("!fig dash_"):
                parts = [x.strip() for x in line[5:].split("|")]
                wid = (reg.get(parts[0]) or {}).get("work_id")
                if wid in out and parts[0] not in [f[0] for f in out[wid]["figs"]]:
                    out[wid]["figs"].append((parts[0], parts[1] if len(parts) > 1 else "", parts[2] if len(parts) > 2 else ""))
    _CARDS[lang] = out
    return out


def table_rows(lang, page):
    """Rows of the comparison table a chapter keeps after its related-work list (chapter 5: physical swarms):
    [(title, url, who, the remaining cells joined)]."""
    body = _body(lang, page)
    m = list(re.finditer(r"^:::related[^\n]*\n.*?\n:::[ \t]*$", body, re.S | re.M))
    rows = []
    for line in (body[m[-1].end():].split("\n") if m else []):
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        t = re.match(r"\[(.+)\]\((https?://[^)\s]+)\)$", c[0]) if len(c) >= 3 and line.strip().startswith("|") else None
        if t:
            rows.append((t.group(1), t.group(2), c[1], ". ".join(x.rstrip(".") for x in c[2:] if x) + "."))
    return rows


def related_rows(lang, page):
    """Rows of a chapter's related-work table: [(title, url, who and when, one line)]."""
    m = re.search(r"^:::related[^\n]*\n(.*?)\n:::[ \t]*$", _body(lang, page), re.S | re.M)
    rows = []
    for line in (m.group(1).split("\n") if m else []):
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        t = re.match(r"\[(.+)\]\((https?://[^)\s]+)\)$", c[0]) if len(c) >= 3 else None
        if t:
            rows.append((t.group(1), t.group(2), c[1], " | ".join(c[2:])))
    return rows


# ---------------------------------------------------------------- Markdown
_MD = []          # the Markdown converter, made on first use: reading data from this module needs no Markdown package
_NBSP_NUM = re.compile(r"(?<=\d) (?=\d{3}(?!\d))")
_SUP = re.compile(r"(?<=[A-Za-zА-Яа-я0-9λ)])\^\(([^)\s]{1,14})\)|(?<=[A-Za-zА-Яа-я0-9λ)])\^([0-9λ−-][0-9,.λ]{0,6})")


def md(text, lang):
    text = text or ""
    if lang == "ru":
        text = _NBSP_NUM.sub(NB, text)
    text = _SUP.sub(lambda m: f"<sup>{m.group(1) or m.group(2)}</sup>", text)
    if not _MD:
        import markdown   # pinned in requirements.txt
        _MD.append(markdown.Markdown(extensions=["tables", "sane_lists", "attr_list"]))
    _MD[0].reset()
    return _MD[0].convert(text)


def md_inline(text, lang):
    return re.sub(r"^<p>(.*)</p>$", r"\1", md(text, lang).strip(), flags=re.S)


# ---------------------------------------------------------------- works and their display fields
_WORKS = {}


def works():
    if not _WORKS:
        for w in catalogue.current():
            _WORKS[w["id"]] = w
    return _WORKS


_PASS = {}


def _passports():
    if not _PASS:
        _PASS.update(en=read_json("data", "i18n", "passports.json"), ru=read_json("data", "i18n", "passports_ru.json"),
                     sup=read_json("data", "i18n", "passports_2026-10-19.json").get("records", {}))
    return _PASS


def date_text(d, lang):
    m = re.match(r"(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?$", str(d or ""))
    if not m:
        return ""
    y, mo, day = m.group(1), m.group(2), m.group(3)
    if mo and day:
        return f"{int(day)}{NB}{MONTHS[lang][int(mo) - 1]} {y}"
    if mo:
        return f"{MONTHS_NOM[lang][int(mo) - 1]} {y}"
    return y


def authors_short(w, lang):
    """A byline for a record that names no organisation: one or two authors, or the first one and "et al."."""
    a = [x.strip() for x in (w.get("authors") or []) if x and x.strip()]
    if not a:
        return ""
    if len(a) <= 2 and not w.get("et_al"):
        return (" и " if lang == "ru" else " and ").join(a)
    return a[0] + (" и др." if lang == "ru" else " et al.")


_DISPLAY = {}


def display_fix(wid, lang, key):
    """A checked display correction of a catalogue field ("title", "who", "date"), the same one the map applies
    (catalogue.display_rules: the source audit of 12 November, the display audit of 13 November, the corrections of 17 November)."""
    if not _DISPLAY:
        _DISPLAY.update(catalogue.display_rules())
    ov = _DISPLAY.get(wid) or {}
    return (ov.get(lang) or {}).get(key) or ov.get(key) if isinstance(ov, dict) else None


def meta_line(wid, lang):
    """Who, what kind of source, when: one line under a work's title."""
    w, P = works()[wid], _passports()
    sup = (P["sup"].get(wid) or {}).get(lang) or {}
    fix_who, fix_date = display_fix(wid, lang, "who"), display_fix(wid, lang, "date")
    if lang == "ru":
        orgs = sup.get("orgs") or (P["ru"].get(wid) or {}).get("institutions_short") or ", ".join(w.get("orgs") or [])
        status = sup.get("status") or (P["en"].get(wid) or {}).get("status_ru") or (P["ru"].get(wid) or {}).get("venue_status")
    else:
        orgs = sup.get("orgs") or (P["en"].get(wid) or {}).get("orgs_en") or ", ".join(w.get("orgs") or [])
        status = sup.get("status") or (P["en"].get(wid) or {}).get("status_en")
    status = status or (w.get("status") or {}).get(lang) or KIND[lang].get(w.get("kind"), "")
    if lang == "en" and re.search(r"[А-Яа-яЁё]", f"{orgs}{status}"):
        orgs, status = ", ".join(w.get("orgs") or []), KIND[lang].get(w.get("kind"), "")
    orgs = fix_who or orgs or authors_short(w, lang)
    date = fix_date or sup.get("date_note") or date_text((P["ru"].get(wid) or {}).get("date_first_public") or w.get("date_first_public"), lang)
    parts = [(c, esc(x.replace("; ", ", "))) for c, x in (("m-o", orgs), ("m-s", status), ("m-d", date)) if x]
    return "".join(f'<span class="{c}">{" · " if i else ""}{x}</span>' for i, (c, x) in enumerate(parts))


def title_of(wid, lang):
    """A work's own title. Works of the 153-record corpus have a checked English title; the registry keeps some in Russian."""
    w, P = works()[wid], _passports()
    sup = (P["sup"].get(wid) or {}).get(lang) or {}
    t = display_fix(wid, lang, "title") or sup.get("title") or (P["en"].get(wid) or {}).get("title_en") or w.get("title")
    return t


def url_of(wid):
    return works()[wid]["urls"]["primary"]


def short_url(u):
    """An address as a link's text: where it leads, without the scheme, cut if long."""
    t = re.sub(r"^https?://(www\.)?", "", u).rstrip("/")
    return t if len(t) <= 58 else t[:56] + "…"


_READER = {}


def reader(wid):
    """The comparison of a study as the page shows it (paper/evidence-matrix.json, records and pending_records)."""
    if not _READER:
        m = read_json("paper", "evidence-matrix.json")
        for r in m["records"] + m.get("pending_records", []):
            if r.get("reader"):
                _READER[r["id"]] = r["reader"]
    return _READER.get(wid)


# ---------------------------------------------------------------- figures
_FIGS = {}


def figure_registry():
    if not _FIGS:
        for name in ("figures.json", "figures-2026-11.json"):
            for f in read_json("data", name)["figures"]:
                _FIGS[f["file"]] = f
    return _FIGS


def derivatives():
    p = os.path.join(ROOT, "data", "field-figures.json")
    return json.load(open(p, encoding="utf-8"))["figures"] if os.path.exists(p) else {}


def fig_id(file):
    return "f-" + re.sub(r"[^a-z0-9]+", "-", os.path.splitext(file)[0].lower()).strip("-")


def chart_asset(file, lang):
    """The file of one of the survey's own charts in a language: dash_scale_dark.png -> dash_scale_ru_dark.png."""
    return re.sub(r"_dark\.png$", f"_{lang}_dark.png", file)


def _kim_result_matrix(lang, original):
    """Read the 16 printed relative changes in Kim et al., arXiv:2512.08296v2 Fig. 2.

    The four source colours are independent, decentralized, centralized and hybrid,
    in that order. The rounded labels are observations, not estimates from box heights.
    Keep the distributions themselves available, unchanged, alongside this reading.
    """
    ru = lang == "ru"
    labels = ("Без связи", "Равные", "С лидером", "Гибрид") if ru else ("Independent", "Peers", "Centralized", "Hybrid")
    rows = (("BrowseComp-Plus", (-35, 9, 0, 6)), ("Finance Agent", (57, 75, 81, 73)),
            ("PlanCraft", (-70, -41, -50, -39)), ("Workbench", (-11, 6, -1, -1)))
    title = "Изменение результата относительно одиночного агента, %" if ru else "Relative change from a single agent, %"
    show = "Исходный рисунок: распределения по моделям" if ru else "Original figure: distributions across models"
    first = "Задача" if ru else "Task"
    h = [f'<div class="fig-reading"><table class="result-matrix"><caption>{title}</caption><thead><tr><th scope="col">{first}</th>']
    h.extend(f'<th scope="col">{label}</th>' for label in labels)
    h.append('</tr></thead><tbody>')
    for task, values in rows:
        h.append(f'<tr><th scope="row">{task}</th>')
        for v in values:
            sign = 'gain' if v > 0 else 'loss' if v < 0 else 'even'
            value = f'{v:+d}'.replace('-', '−') if v else '0'
            h.append(f'<td class="{sign}" style="--tint:{0.08 + abs(v) / 260:.3f}">{value}%</td>')
        h.append('</tr>')
    h.append(f'</tbody></table><details class="print-figure"><summary>{show}</summary>{original}</details></div>')
    return ''.join(h)


def figure_html(spec, wid, lang, ui, site, C=None):
    """One figure: the derivative (embedded in the self-contained file, a lazy local asset on the site) at its real
    proportions, the caption and credit of the card, and the way to the original. A chart of the survey itself
    (wid None) has no outside original: its link stays on the figure."""
    file, cap, credit = spec
    C = C or read_json("field", f"{lang}.json")
    if file in C.get("figure_readings", {}):
        note = C["figure_readings"][file]
        rows = "".join(f'<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k, v in note["counts"])
        return (f'<figure class="sample source-counts" id="{fig_id(file)}"><figcaption><strong>{esc(note["title"])}</strong></figcaption>'
                f'<dl>{rows}</dl><p>{esc(note["caption"])} <a href="{esc(C["figure_sources"][file])}">{ui["orig"]}</a></p></figure>')
    d = derivatives()[file if wid else chart_asset(file, lang)]
    reg = figure_registry().get(file, {})
    if site:
        src = "../" + d["file"]
    else:
        with open(os.path.join(ROOT, d["file"]), "rb") as f:
            src = "data:image/webp;base64," + base64.b64encode(f.read()).decode("ascii")
    capt, cred = md_inline(cap, lang), md_inline(credit, lang)
    origin = C.get("figure_sources", {}).get(file) or reg.get("source_url") or (url_of(wid) if wid else None)
    alt = esc(plain(capt)[:240])
    href = f'href="{esc(origin)}" target="_blank" rel="noopener"' if origin else f'href="#{fig_id(file)}"'
    guide_text = C.get("figure_guides", {}).get(file)
    guide = f'<strong class="fg-guide">{esc(guide_text)}</strong>' if guide_text else ""
    orig = f' <a href="{esc(origin)}" target="_blank" rel="noopener">{ui["orig"]}</a>' if origin else ""
    image = (f'<a class="fg-open" {href} aria-label="{esc(ui["zoom"])} — {alt}">'
             f'<img src="{src}" width="{d["w"]}" height="{d["h"]}" alt="{alt}" loading="lazy" decoding="async"></a>')
    if file == 'kim-scaling-agent-systems_fig3.png':
        image = _kim_result_matrix(lang, image)
    return (f'<figure class="fg" id="{fig_id(file)}">{image}'
            f'<figcaption>{guide}<span class="fg-cap">{capt}</span> <span class="fg-credit">{cred}{orig}</span></figcaption></figure>')


# ---------------------------------------------------------------- blocks
def blocks(C):
    return C.get("research") or []


def block_works(b):
    """Ids of every work of a block: the featured ones, then the shelf, in page order."""
    return [w["id"] for w in b.get("works", [])] + [i for g in b.get("shelf", []) for i in g["ids"]]


def page_works(C):
    """Ids of every work on the page, in page order; a work sits in one block only."""
    out = [w for b in blocks(C) for w in block_works(b)]
    dup = sorted({w for w in out if out.count(w) > 1})
    assert not dup, f"works placed in more than one block: {dup}"
    return out


def chart_figs(lang):
    """The survey's own charts of the 3 October snapshot, as content/<lang>/ch01.md shows them: [(file, caption, credit)]."""
    out = []
    for line in _body(lang, "ch01").split("\n"):
        if line.startswith("!fig dash_"):
            parts = [x.strip() for x in line[5:].split("|")]
            out.append((parts[0], parts[1], parts[2] if len(parts) > 2 else ""))
    return out


def timeline(lang):
    """The chronicle of content/<lang>/ch02.md: [(date as text, the event as Markdown)], oldest first as written there."""
    m = re.search(r"^:::timeline[^\n]*\n(.*?)\n:::[ \t]*$", _body(lang, "ch02"), re.S | re.M)
    out = []
    for line in (m.group(1).split("\n") if m else []):
        if "|" not in line:
            continue
        d, text = (x.strip() for x in line.split("|", 1))
        q = re.fullmatch(r"(\d{2})\.(\d{2})\.(\d{4})", d)
        when = f"{int(q.group(1))}{NB}{MONTHS[lang][int(q.group(2)) - 1]} {q.group(3)}" if q else d
        out.append((when, text))
    return out


def part_id(b, part):
    return f'r-{b["id"]}-{part["type"]}'


def local_ids(C):
    """Every address a research block adds to the page: blocks, their generated parts, works and figures."""
    out = []
    ru = cards("ru")
    for b in blocks(C):
        out.append("r-" + b["id"])
        for part in b.get("parts", []):
            out.append(part_id(b, part))
            if part["type"] == "charts":
                out += [fig_id(f[0]) for f in chart_figs("ru")]
        for wid in block_works(b):
            out.append("w-" + wid)
            out += [fig_id(f[0]) for f in ru[wid]["figs"]]
    return out


def used_figures(C=None, lang=None):
    """Files of the figures the blocks show, in page order: the figures of the cards, then the survey's own charts in
    one language (both languages when lang is None, which is what the derivatives are built for)."""
    C = C or read_json("field", "ru.json")
    ru, out = cards("ru"), []
    for b in blocks(C):
        for wid in block_works(b):
            out += [f[0] for f in ru[wid]["figs"] if f[0] not in out and f[0] not in C.get("figure_readings", {})]
    if any(part["type"] == "charts" for b in blocks(C) for part in b.get("parts", [])):
        for l in ((lang,) if lang else ("ru", "en")):
            out += [chart_asset(f[0], l) for f in chart_figs(l)]
    return out


def plural(n, forms, lang):
    if lang == "en":
        return forms[0] if n == 1 else forms[1]
    n10, n100 = n % 10, n % 100
    if n10 == 1 and n100 != 11:
        return forms[0]
    if 2 <= n10 <= 4 and not 12 <= n100 <= 14:
        return forms[1]
    return forms[2]


def _links(h, here, site):
    """A link to a card: on this page if the card is here; else the dated survey (site) or the work's source (alone)."""
    def rep(m):
        wid = m.group(1)
        if wid in here:
            return f'href="#w-{wid}"'
        if site:
            return f'href="{SURVEY_PAGE}#w-{wid}"'
        return f'href="{esc(url_of(wid))}" target="_blank" rel="noopener"' if wid in works() else 'href="#"'
    h = re.sub(r'href="#w-([^"]+)"', rep, h)
    return re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', h)


_CH = {"ru": re.compile(r"(?<![А-Яа-яЁё])(?:(глава|главе|главы|главу|главах)|гл\.)\s+(\d{1,2})((?:\s*(?:,|и)\s*\d{1,2})*)"),
       "en": re.compile(r"\b(?:(Chapters?)|Ch\.)\s+(\d{1,2})((?:\s*(?:,|and)\s*\d{1,2})*)")}
_CH_WORD = {"ru": {"глава": ("блок", "блоки"), "главе": ("блоке", "блоках"), "главы": ("блоки", "блоки"), "главу": ("блок", "блоки"),
                   "главах": ("блоках", "блоках"), None: ("блок", "блоки")},
            "en": {"Chapter": ("the section", "the sections"), "Chapters": ("the sections", "the sections"), None: ("the section", "the sections")}}


def _chapters(h, lang, C):
    """A reference to a chapter of the survey ("глава 4", "Ch. 4") becomes a link to the block of this page that holds
    that chapter's works, named as the block is named."""
    where = C.get("chapters") or {}
    names = {b["id"]: b["name"] for b in blocks(C)}

    def rep(m):
        nums = [int(x) for x in re.findall(r"\d+", m.group(2) + (m.group(3) or ""))]
        ids = []
        for n in nums:
            bid = where.get(f"ch{n:02d}")
            if not bid or bid not in names:
                return m.group(0)
            if bid not in ids:
                ids.append(bid)
        one, many = _CH_WORD[lang].get(m.group(1), _CH_WORD[lang][None])
        q = ("«{}»", " и ") if lang == "ru" else ("“{}”", " and ")
        links = [f'<a href="#r-{i}">' + q[0].format(names[i]) + "</a>" for i in ids]
        return (one if len(ids) == 1 else many) + " " + (", ".join(links[:-1]) + q[1] + links[-1] if len(links) > 1 else links[0])
    parts = re.split(r"(<[^>]+>)", h)
    return "".join(x if x.startswith("<") else _CH[lang].sub(rep, x) for x in parts)


def card_body(wid, lang, ui, here, site, with_figs=True, C=None, skip_figs=()):
    """Render the card body, omitting figures already shown beside its result."""
    c = cards(lang)[wid]
    h = _links(md(c["body"], lang), here, site)
    if C:
        h = _chapters(h, lang, C)
    h = re.sub(r"<table>(.*?)</table>", r'<div class="tw"><table>\1</table></div>', h, flags=re.S)
    figs = "".join(figure_html(f, wid, lang, ui, site, C) for f in c["figs"] if f[0] not in skip_figs) if with_figs else ""
    return f'<div class="wb">{h}{figs}</div>'


def fnum(n, lang):
    """A number as the page prints it: 1 024 in Russian (no-break space), 1,024 in English."""
    s = f"{n:,}" if isinstance(n, int) else str(n).replace(".", "," if lang == "ru" else ".")
    return s.replace(",", " ") if lang == "ru" and isinstance(n, int) else s


def route_html(route):
    """A schematic of one documented path, not a drawing of the whole population."""
    kind, title, note = route
    paths = {
        "hub": ("M14 30 62 30 114 10 M62 30 114 50", [(14,30), (62,30), (114,10), (114,50)]),
        "peer": ("M20 46 63 11 106 46 20 46", [(20,46), (63,11), (106,46)]),
        "local": ("M12 44 48 19 82 43 116 17", [(12,44), (48,19), (82,43), (116,17)]),
        "store": ("M16 16 52 30 M16 46 52 30 M76 30 114 30", [(16,16), (16,46), (114,30)]),
        "hubstore": ("M22 14 96 30 M46 37 96 30 M46 51 96 30", [(22,14), (46,37), (46,51)]),
        "select": ("M17 10 63 10 99 30 M17 30 99 30 M17 50 63 50 99 30", [(17,10), (17,30), (17,50)]),
    }
    path, points = paths[kind]
    lead = {"hub": (62,30), "hubstore": (22,14)}.get(kind)
    nodes = "".join(f'<circle cx="{x}" cy="{y}" r="{7 if (x,y) == lead else 4}"/>' for x, y in points)
    if kind in ("store", "hubstore", "select"):
        x = 52 if kind == "store" else 94
        nodes += f'<rect x="{x}" y="21" width="24" height="18" rx="3"/><path class="store-mark" d="M{x+5} 27h14m-14 6h10"/>'
    return (f'<figure class="route"><svg aria-hidden="true" viewBox="0 0 132 60">'
            f'<path class="threads" d="{path}"/>{nodes}</svg><figcaption><strong>{esc(title)}</strong>'
            f'<span>{esc(note)}</span></figcaption></figure>')


def sample_figure(lang):
    """Lengths count records in our catalogue. No agents or inferred populations are plotted."""
    import scale_types as ST
    s = ST.stats()
    counts = [s["team"]["n"], s["society"]["n"], *(s["outcomes"][k] for k in ("O", "X", "U", "E"))]
    names = (["Команда", "Популяция", "Другая величина", "Размер не указан", "Только аннотация или запись", "Вне подсчёта"]
             if lang == "ru" else ["Team", "Population", "Another quantity", "Size unstated", "Entry or abstract only", "Outside the count"])
    title = (f'{s["records"]} записей нашего каталога' if lang == "ru" else f'{s["records"]} records in our catalogue')
    bars = "".join(f'<i style="flex:{n}"></i>' for n in counts)
    legend = "".join(f'<li><i></i>{name}<b>{n}</b></li>' for name, n in zip(names, counts))
    return f'<figure class="sample"><figcaption>{title}</figcaption><div class="sample-bar" aria-hidden="true">{bars}</div><ul>{legend}</ul></figure>'


def _section(h3, paras, items=None, sid=None):
    """A passage of connecting text: its heading on the left, paragraphs and an optional numbered list on the right."""
    L = [f'<div class="rs-row rs-synth"{f" id={chr(34)}{sid}{chr(34)}" if sid else ""}>', f'<div class="rs-side"><h3>{h3}</h3></div>', '<div class="rs-main">']
    L += [f"<p>{x}</p>" for x in paras or []]
    if items:
        L += ['<ol class="pts">'] + [f"<li>{x}</li>" for x in items] + ["</ol>"]
    return L + ["</div>", "</div>"]


def _work_link(wid, lang, here, site):
    t = esc(title_of(wid, lang))
    if wid in here:
        return f'<a href="#w-{wid}">{t}</a>'
    return f'<a href="{esc(url_of(wid))}" target="_blank" rel="noopener">{t}</a>'


def scale_number(r, lang, q):
    """A row's number as the page prints it, with its qualifier: 1 024, ≈10 000, "at least 4", 100–101."""
    if r["n"] is None:
        return ""
    n = fnum(r["n"], lang)
    if r["q"] == ">=" and r.get("upper") is not None:
        return q["to"].replace("{u}", fnum(r["upper"], lang)).replace("{}", n)
    return q[r["q"]].replace("{}", n) if r["q"] in q else n


def scale_part(lang, b, part, C, here, site):
    """The table of data/scale-2026-11.json, all of the catalogue's records in it: the two samples of comparable
    configurations with their medians, each other kind of number, and the records without a number, not read beyond the
    catalogue row, or outside the count. A row gives what the number counts, how many records, the sizes and named
    examples. The median of a sample that holds bounds is an interval (scale_types.stats)."""
    import scale_types as ST
    s, T, O, Q = ST.stats(), part["types"], part["outcomes"], C["labels"]["s1q"]
    by = {r["id"]: r for r in ST.rows()}
    head = "".join(f"<th>{c}</th>" for c in part["cols"])
    cell = lambda k, v: f'<td data-l="{esc(plain(part["cols"][k]))}">{v}</td>'
    examples = lambda ids: "; ".join(_work_link(w, lang, here, site) + (f" ({scale_number(by[w], lang, Q)})" if by[w]["n"] is not None else "") for w in ids)
    body = []
    for kind in ST.ORDER:
        rs = ST.rows(kind, "C" if kind in ST.DRAWN else "O")
        # "unsized" numbers are counts of roles, a depth or a number of another configuration: no range of sizes to print
        v = [] if kind == "unsized" else sorted((r for r in rs if r["n"] is not None and not r.get("range")), key=ST.lower)
        size = "—"
        if v and kind in ST.DRAWN:
            med = ST.median_text([fnum(x, lang) for x in s[kind]["median"]])
            size = part["size"].format(med=med, lo=scale_number(v[0], lang, Q), hi=scale_number(v[-1], lang, Q))
        elif v:          # another unit: the span of the numbers as stated, their qualifiers are in the list by name
            size = fnum(v[0]["n"], lang) if v[0]["n"] == v[-1]["n"] else part["range"].format(lo=fnum(v[0]["n"], lang), hi=fnum(v[-1]["n"], lang))
        body.append(f'<tr><td><strong>{T[kind]["name"]}</strong><br>{T[kind]["what"]}</td>{cell(1, len(rs))}{cell(2, size)}<td>{examples(T[kind]["ex"])}</td></tr>')
    for o in ("X", "U", "E"):
        body.append(f'<tr><td><strong>{O[o]["name"]}</strong><br>{O[o]["what"]}</td>{cell(1, s["outcomes"][o])}{cell(2, "—")}<td>{examples(O[o]["ex"])}</td></tr>')
    assert sum(len(ST.rows(k, "C" if k in ST.DRAWN else "O")) for k in ST.ORDER) + sum(s["outcomes"][o] for o in ("X", "U", "E")) == s["records"]
    more = part["more"][0].format(list=f'<a href="../data/scale-2026-11.md">{part["more"][1]}</a>', data=f'<a href="../data/scale-2026-11.json">{part["more"][2]}</a>') if site \
        else part["more"][0].format(list="SCALE.md", data="data/scale-2026-11.json")
    L = [f'<div class="rs-row rs-synth" id="{part_id(b, part)}">', f'<div class="rs-side"><h3>{part["h3"]}</h3><p class="w-m">{part["note"]}</p></div>',
         '<div class="rs-main">'] + [f"<p>{x}</p>" for x in part.get("p", [])]
    L += ['<div class="wb"><div class="tw"><table>', f"<thead><tr>{head}</tr></thead>", "<tbody>"] + body + ["</tbody>", "</table></div></div>", f'<p class="w-m">{more}</p>', "</div>", "</div>"]
    return L


def timeline_part(lang, b, part, C, here, site):
    """The chronicle: every dated event of content/<lang>/ch02.md, closed until asked for."""
    rows = timeline(lang)
    L = [f'<details class="rel" id="{part_id(b, part)}">', f'<summary>{plural(len(rows), part["summary"], lang).format(n=len(rows))}</summary>', "<ul>"]
    L += [f'<li class="rs-row"><span class="rs-side"><span class="w-m">{when}</span></span>'
          f'<span class="rs-main w-l">{_chapters(_links(md_inline(text, lang), here, site), lang, C)}</span></li>' for when, text in rows]
    return L + ["</ul>", "</details>"]


def charts_part(lang, b, part, C, here, site):
    """The six charts of the 3 October snapshot, dated as such, closed until asked for."""
    L = [f'<details class="rel" id="{part_id(b, part)}">', f'<summary>{part["summary"]}</summary>', '<div class="rs-row rel-in">',
         f'<div class="rs-side"><p class="w-m">{part["note"]}</p></div>', '<div class="rs-main">']
    L += [figure_html(f, None, lang, C["rui"], site, C) for f in chart_figs(lang)]
    return L + ["</div>", "</div>", "</details>"]


def table_part(lang, b, part, C, here, site):
    """The comparison table a chapter keeps after its related-work list, as rows that open on request."""
    rows = table_rows(lang, part["page"])
    L = [f'<details class="rel" id="{part_id(b, part)}">', f'<summary>{plural(len(rows), part["summary"], lang).format(n=len(rows))}</summary>', "<ul>"]
    L += [f'<li class="rs-row"><span class="rs-side"><a href="{esc(u)}" target="_blank" rel="noopener">{md_inline(t, lang)}</a>'
          f'<span class="w-m">{_links(md_inline(who, lang), here, site)}</span></span>'
          f'<span class="rs-main w-l">{_chapters(_links(md_inline(line, lang), here, site), lang, C)}</span></li>' for t, u, who, line in rows]
    return L + ["</ul>", "</details>"]


PARTS = {"scale": scale_part, "timeline": timeline_part, "charts": charts_part, "table": table_part}


def block_html(lang, b, C, site, inset=""):
    """Keep each new comparison beside the experiment it helps interpret."""
    ui, mine, here = C["rui"], block_works(b), set(page_works(C))
    cs, F = cards(lang), fields_of(b)
    missing = [w for w in mine if w not in cs or w not in works()]
    assert not missing, f"block {b['id']}: no card or catalogue record for {missing}"
    body = lambda wid, **kw: card_body(wid, lang, ui, here, site, C=C, **kw)
    # A block that directly follows or precedes another one (the same scene before both) joins it without a fade.
    bs = blocks(C)
    k = bs.index(b)
    cls = "rs" + (" rs-jt" if k and bs[k - 1]["after"] == b["after"] else "") + (" rs-jb" if k + 1 < len(bs) and bs[k + 1]["after"] == b["after"] else "")
    L = [f'<section class="{cls}" id="r-{b["id"]}" data-name="{esc(b["name"])}" aria-labelledby="r-{b["id"]}-h">', '<div class="rs-in">',
         '<header class="rs-head">', f'<p class="eyebrow">{b["eyebrow"]}</p><h2 id="r-{b["id"]}-h">{b["h2"]}</h2>',
         f'<p class="rs-opening">{b["opening"]}</p></header>']
    if b["id"] == "scale":
        L.append('<div class="sample-intro">' + sample_figure(lang) + '<div class="sample-text">')
    else:
        L.append('<div class="rs-lead">')
    L += [f"<p>{p}</p>" for p in b["lead"]] + ["</div>"]
    if b["id"] == "scale":
        L.append("</div>")
    for fw in b.get("works", []):
        wid = fw["id"]
        c, r = cs[wid], reader(wid)
        assert r and all(r[lang].get(k) for k in F), f"featured study {wid}: its comparison in paper/evidence-matrix.json lacks one of {F}"
        L += [f'<article class="fw" id="w-{wid}"><header class="study-heading">',
              f'<h3><a href="{esc(url_of(wid))}" target="_blank" rel="noopener">{esc(title_of(wid, lang))}</a></h3>',
              f'<p class="w-m">{meta_line(wid, lang)}</p></header>', '<div class="study-overview">']
        # Readers see the task and the way information travels before the headline result.
        L.append('<div class="study-setup"><dl class="fw-dl">')
        for k in ("task", "setup" if "setup" in F else "aggregator"):
            L.append(f'<div><dt>{ui["dl"][k]}</dt><dd>{r[lang][k]}</dd></div>')
        L.append('</dl>')
        if fw.get("route"):
            L.append(route_html(fw["route"]))
        L += ['</div>', f'<p class="fw-lead">{_links(md_inline(c["lead"], lang), here, site)}</p></div>']
        featured_figs = [fw[key] for key in ("fig", "companion") if key in fw]
        for name in featured_figs:
            spec = next(f for f in c["figs"] if f[0] == name)
            L.append(figure_html(spec, wid, lang, ui, site, C))
        L += [f'<details class="fw-more"><summary>{ui["more"]}</summary>', '<dl class="fw-dl conditions">']
        for k in F:
            if k not in ("task", "setup", "aggregator"):
                L.append(f'<div><dt>{ui["dl"][k]}</dt><dd>{r[lang][k]}</dd></div>')
        L += ['</dl>', body(wid, skip_figs=featured_figs), '</details>']
        L.append("</article>")
        # Price: give the baseline audit before the new controls. Other comparisons
        # follow the first featured study. Keep each chapter and its canvas fade intact.
        if inset and (wid == 'pace-baseline-ladder' or b['id'] != 'price'):
            L.append(inset)
            inset = ''
    for S in ([b["synth"]] if b.get("synth") else []) + (b.get("more") or []):
        L += _section(S["h3"], S.get("p"), S.get("ol"))
    for part in b.get("parts", []):
        if part.get("at") != "end":
            L += PARTS[part["type"]](lang, b, part, C, here, site)
    if inset:  # e.g. the register in the concluding chapter, which has no featured study
        L.append(inset)
    L.append('<div class="rs-shelf">')
    n = sum(len(g["ids"]) for g in b.get("shelf", []))
    if n:
        L.append(f'<h3 class="rs-shelf-h">{plural(n, ui["shelf"], lang).format(n=n)}</h3>')
    for g in b.get("shelf", []):
        L += ['<section class="grp">', f'<h4>{g["h3"]}</h4>']
        for wid in g["ids"]:
            c = cs[wid]
            L += [f'<details class="w" id="w-{wid}">',
                  f'<summary class="rs-row"><span class="rs-side"><span class="w-t">{esc(title_of(wid, lang))}</span><span class="w-m">{meta_line(wid, lang)}</span></span>'
                  f'<span class="rs-main w-l">{_links(md_inline(c["lead"], lang), here, site).replace("<a ", "<span ").replace("</a>", "</span>")}</span></summary>',
                  '<div class="shelf-body">',
                  f'<p class="w-src"><a href="{esc(url_of(wid))}" target="_blank" rel="noopener">{esc(short_url(url_of(wid)))}</a></p>',
                  body(wid), "</div>", "</details>"]
        L.append("</section>")
    pages = b.get("related") or []
    pages = [pages] if isinstance(pages, str) else pages
    rows = [r for pg in pages for r in related_rows(lang, pg)]
    if rows:
        L += ['<details class="rel">', f'<summary>{plural(len(rows), ui["related"], lang).format(n=len(rows))}</summary>', "<ul>"]
        L += [f'<li class="rs-row"><span class="rs-side"><a href="{esc(u)}" target="_blank" rel="noopener">{md_inline(t, lang)}</a>'
              f'<span class="w-m">{md_inline(who, lang)}</span></span>'
              f'<span class="rs-main w-l">{_chapters(_links(md_inline(line, lang), here, site), lang, C)}</span></li>' for t, u, who, line in rows]
        L += ["</ul>", "</details>"]
    for part in b.get("parts", []):
        if part.get("at") == "end":       # a part that belongs with the lists at the end of the block
            L += PARTS[part["type"]](lang, b, part, C, here, site)
    L += ["</div>", f'<p class="rs-bridge">{b["bridge"]}</p>', "</div>", "</section>"]
    return L
