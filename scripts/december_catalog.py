#!/usr/bin/env python3
"""The December 2026 selection as the repository shows it: the catalogue section and a BibTeX file of its own.

  python scripts/december_catalog.py        # writes updates/2026-12-22/references.bib

scripts/build_catalog.py writes both catalogue sections and the BibTeX in one run. Everything is read from
updates/2026-12-22/evidence.json each time: how many sources there are, their kinds and dates, and which of them the
catalogue already holds (those are marked as new versions rather than new works). The selection is counted apart
from the 3 October corpus and from the 17 November catalogue. The groups are those of the list of December sources on
the Field page (scripts/december.py); a record it has not placed goes under "Further reading".
"""
import json
import os
import re
import sys
import unicodedata
from collections import Counter
from urllib.parse import urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_field as F
import december

FOLDER = "updates/2026-12-22"
EVIDENCE = os.path.join(ROOT, FOLDER, "evidence.json")
BIB_PATH = FOLDER + "/references.bib"
READ_ON = "2026-12-22"                  # literature cutoff and day of the original Hacker News snapshot
ARXIV = re.compile(r"arxiv\.org/(?:abs|html|pdf)/(\d{4}\.\d{4,5})")
KINDS = {"preprint": ("препринт", "preprint"), "field-report": ("отчёт", "report"),
         "account": ("рассказ разработчика", "developer account")}
AFFILIATION_RU = {"Baidu (affiliation only; work done outside Baidu)": "Baidu (только аффилиация: работа выполнена вне Baidu)",
                  "Independent researchers, Kuala Lumpur": "Независимые исследователи, Куала-Лумпур"}
# Corporate authors of several words, braced in BibTeX so that they are not read as a first and a last name; an author
# written as one word (METR, Replit) is braced as well.
ORGANISATIONS = {"Hugging Face", "Anthropic Institute", "Epoch AI"}


def records():
    with open(EVIDENCE, encoding="utf-8") as f:
        return json.load(f)


def _address(url):
    """The same page under the same key: without the fragment and the closing slash."""
    return url.split("#")[0].rstrip("/")


def _arxiv_numbers(r):
    found = {re.sub(r"v\d+$", "", (r.get("identifiers") or {}).get("arxiv") or "")}
    for u in (r.get("urls") or {}).values():
        m = ARXIV.search(u) if isinstance(u, str) else None
        if m:
            found.add(m.group(1))
    return found - {""}


def catalogued(recs):
    """{December id: (catalogue record, day it was added or "")} for the works the catalogue already holds."""
    days = {r["id"]: "2026-11-12" for r in F.additions()}
    days.update({r["id"]: "2026-11-17" for r in F.additions_later()})
    index = {}
    for r in F.catalogue_records()[0]:
        url = (r.get("urls") or {}).get("primary") or ""
        for key in _arxiv_numbers(r) | ({_address(url)} if url else set()):
            index.setdefault(key, (r, days.get(r["id"], "")))
    out = {}
    for r in recs:
        m = ARXIV.search(r["url"])
        hit = (index.get(m.group(1)) if m else None) or index.get(_address(r["url"]))
        if hit:
            out[r["id"]] = hit
    return out


def summary(recs=None):
    recs = records() if recs is None else recs
    kinds, known = Counter(r["kind"] for r in recs), catalogued(recs)
    return dict(n=len(recs), preprints=kinds["preprint"], reports=kinds["field-report"], accounts=kinds["account"],
                known=len(known), new=len(recs) - len(known), first=min(r["date"] for r in recs), last=max(r["date"] for r in recs),
                arxiv=all(ARXIV.search(r["url"]) for r in recs if r["kind"] == "preprint"),
                known_names=[_short(r["title"]) for r in recs if r["id"] in known])


def url(rid):
    """The primary source of one December record, by its id (KeyError when the record is gone)."""
    return {r["id"]: r["url"] for r in records()}[rid]


def _short(title):
    head = title.split(":")[0]
    return head if head != title and len(head) <= 30 else title


def ru_count(n, one, few, many):
    if n % 10 == 1 and n % 100 != 11:
        return f"{n} {one}"
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return f"{n} {few}"
    return f"{n} {many}"


def en_count(n, word):
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def kinds_text(s, lang):
    """The split by kind, e.g. "21 arXiv preprints, 6 reports and 2 developer accounts"."""
    if lang == "ru":
        parts = [ru_count(s["preprints"], "препринт", "препринта", "препринтов") + (" arXiv" if s["arxiv"] else ""),
                 ru_count(s["reports"], "отчёт", "отчёта", "отчётов"),
                 ru_count(s["accounts"], "рассказ разработчика", "рассказа разработчиков", "рассказов разработчиков")]
        parts = [p for p, k in zip(parts, ("preprints", "reports", "accounts")) if s[k]]
        return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " и " + parts[-1]
    parts = [en_count(s["preprints"], ("arXiv " if s["arxiv"] else "") + "preprint"), en_count(s["reports"], "report"),
             en_count(s["accounts"], "developer account")]
    parts = [p for p, k in zip(parts, ("preprints", "reports", "accounts")) if s[k]]
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def groups(recs):
    by_id, out, used = {r["id"]: r for r in recs}, [], set()
    for ru, en, ids in getattr(december, "GROUPS", ()):
        rows = [by_id[k] for k in ids.split() if k in by_id]
        used.update(r["id"] for r in rows)
        if rows:
            out.append((ru, en, rows))
    rest = [r for r in recs if r["id"] not in used]
    if rest:
        out.append(("Другие работы", "Further reading", rest))
    return out


def md(text):
    """Source text inside Markdown: no accidental formulas, emphasis, links or tags."""
    return re.sub(r"([$*\[\]<])", r"\\\1", text)


def _revision(r, hit, lang):
    old, day = hit
    when = F.date_text(day, lang) if day else ""
    if lang == "ru":
        what = f"это версия {r['version']} на arXiv той же работы" if r.get("version") else "это та же работа"
        note = f"Не новая работа: {what}, что в записи " + (f"от {when}" if when else "каталога")
        other = f" (там — «{old['title']}»)"
    else:
        what = f"this is arXiv {r['version']} of" if r.get("version") else "this is the same work as"
        note = f"Not a new work: {what} the record " + (f"added on {when}" if when else "already in the catalogue")
        other = f" (listed there as “{old['title']}”)"
    return note + (md(other) if old.get("title") and old["title"] != r["title"] else "") + "."


def entry(r, lang, known):
    ru = lang == "ru"
    who = r["authors"]
    who = ", ".join(who) if len(who) <= 2 else who[0] + (" и др." if ru else " et al.")
    orgs = "; ".join(AFFILIATION_RU.get(o, o) if ru else o for o in r.get("affiliations") or [])
    date = r["date"]
    if r.get("date_basis"):
        date += " (дата публикации на HN)" if ru else " (date of the HN submission)"
    kind = KINDS.get(r["kind"], (r["kind"], r["kind"]))[0 if ru else 1] + (f", {r['version']}" if r.get("version") else "")
    line = f"- [{md(r['title'])}]({r['url']}) — " + " · ".join(md(x) for x in (who, orgs, date, kind) if x) + "."
    if r["id"] in known:
        line += f" **{_revision(r, known[r['id']], lang)}**"
    line += f" {md(r[lang])} " + ("*Где смотреть:*" if ru else "*Where to look:*") + f" {md(r['locator'])}."
    links = []
    if r.get("hn"):
        h = r["hn"]
        text = f"HN: рейтинг {h['points']}, комментариев {h['comments']}" if ru else f"HN: {h['points']} points, {en_count(h['comments'], 'comment')}"
        links.append(f"[{text}]({h['url']})")
    if r.get("x"):
        links.append(f"[{'пост в X' if ru else 'post on X'}]({r['x']})")
    return line + (" " + " · ".join(links) + "." if links else "")


def count_note(lang):
    s = summary()
    if lang == "ru":
        return f"декабрьская подборка 2026, отдельно от этих чисел: {ru_count(s['n'], 'источник', 'источника', 'источников')}, из них новых для каталога {s['new']}"
    return f"December 2026 selection, counted apart: {en_count(s['n'], 'source')}, {s['new']} of them new to the catalogue"


def section(lang):
    """The lines of one catalogue's December section."""
    recs = records()
    s, known, ru = summary(recs), catalogued(recs), lang == "ru"
    first, last, read = (F.date_text(d, lang) for d in (s["first"], s["last"], READ_ON))
    names = ", ".join(s["known_names"])
    if ru:
        title = "Декабрь 2026: новые свидетельства"
        intro = (f"Датированная подборка декабрьской редакции, публикации по {read} года: {ru_count(s['n'], 'источник', 'источника', 'источников')} "
                 f"({kinds_text(s, lang)}), даты от {first} до {last}. ")
        if s["known"]:
            intro += f"Новых для каталога — {s['new']}; {names} — более поздняя версия уже записанной работы. "
        intro += "Числа выше относятся к прежним выборкам. Для декабрьских работ в PDF есть отдельная таблица."
        how = (f"Брали случаи, где видно, что передавалось между агентами и по чему судили об успехе; это целевой отбор, а не "
               f"систематический обзор ([как искали и отбирали]({FOLDER}/METHOD.md)). Сравнения и графики стоят на сайте внутри тех "
               f"исследовательских блоков, к которым относятся ([по-русски]({F.BASE}ru/#december) · [in English]({F.BASE}en/#december)). "
               f"[BibTeX этой подборки]({BIB_PATH}). "
               f"Рейтинги Hacker News (сняты 22–23 декабря 2026 года) и посты в X показывают, что привлекло внимание; это не результаты работ.")
    else:
        title = "December 2026: new evidence"
        intro = (f"A dated selection for the December edition, covering publications through {read}: {en_count(s['n'], 'source')} ({kinds_text(s, lang)}), "
                 f"dated {first} to {last}. ")
        if s["known"]:
            intro += f"{s['new']} are new to this catalogue; {names} {'is a later version' if s['known'] == 1 else 'are later versions'} of work it already holds. "
        intro += "The counts above retain the earlier samples. December evidence is tabulated separately in the PDF."
        how = (f"We looked for cases where one can tell what passed between agents and how success was judged; it is a purposive "
               f"selection, not a systematic review ([how we searched and chose]({FOLDER}/METHOD.md)). The comparisons and charts are "
               f"on the site, inside the research blocks they bear on ([English]({F.BASE}en/#december) · [Русский]({F.BASE}ru/#december)). "
               f"[BibTeX of this selection]({BIB_PATH}). Hacker News scores (read on 22–23 December 2026) and posts on X show what drew attention; "
               f"they are not results.")
    out = ['<a id="december"></a>', "", f"## {title}", "", intro, "", how, ""]
    for ru_name, en_name, rows in groups(recs):
        out += [f"### {ru_name if ru else en_name}", ""] + [entry(r, lang, known) for r in rows] + [""]
    return out


# ------------------------------------------------------------------------------------------------ BibTeX
_ACCENTS = {"\u0301": "'", "\u0300": "`", "\u0302": "^", "\u0308": '"', "\u0303": "~", "\u0327": "c", "\u030c": "v",
            "\u0304": "=", "\u0307": ".", "\u0306": "u", "\u030b": "H", "\u0328": "k", "\u030a": "r"}
_LETTERS = {"ø": r"{\o}", "Ø": r"{\O}", "ł": r"{\l}", "Ł": r"{\L}", "ß": r"{\ss}", "æ": r"{\ae}", "Æ": r"{\AE}", "ı": r"{\i}",
            "–": "--", "—": "---", "‘": "`", "’": "'", "“": "``", "”": "''", "…": r"\ldots{}", "×": r"$\times$",
            "≥": r"$\geq$", "≤": r"$\leq$", "→": r"$\rightarrow$", "\u00a0": "~"}


def tex(text):
    """LaTeX-safe ASCII for the characters that occur in titles and names; anything else is left as UTF-8."""
    out = []
    for ch in text:
        if ch in "&%#_$":
            out.append("\\" + ch)
        elif ch in "{}":
            out.append("\\" + ch)
        elif ch == "~":
            out.append(r"\textasciitilde{}")
        elif ch == "^":
            out.append(r"\textasciicircum{}")
        elif ch == "\\":
            out.append(r"\textbackslash{}")
        elif ch in _LETTERS:
            out.append(_LETTERS[ch])
        else:
            parts = unicodedata.normalize("NFD", ch)
            if len(parts) == 2 and parts[1] in _ACCENTS:
                mark, base = _ACCENTS[parts[1]], r"\i" if parts[0] == "i" else parts[0]
                out.append("{\\%s{%s}}" % (mark, base))
            else:
                out.append(ch)
    return "".join(out)


def _existing_keys():
    """arXiv number or address -> BibTeX key, from the files the repository already ships, so one work keeps one key."""
    keys = {}
    for name in ("paper/references-2026-12.bib", "paper/references-2026-11.bib", "updates/2026-11-17/references.bib",
                 "updates/2026-11-12/references.bib", "data/bib/works.bib"):
        path = os.path.join(ROOT, name)
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as f:
            text = f.read()
        for block in re.split(r"(?m)^(?=@)", text):
            head = re.match(r"@\w+\{\s*([^,\s]+)\s*,", block)
            if not head:
                continue
            for value in re.findall(r"(?mi)^\s*(?:eprint|url)\s*=\s*[{\"]([^}\"]+)[}\"]", block):
                m = ARXIV.search(value) or re.fullmatch(r"(\d{4}\.\d{4,5})(?:v\d+)?", value)
                keys.setdefault(m.group(1) if m else _address(value), head.group(1))
    return keys


def bibtex():
    recs = records()
    keys, known, used = _existing_keys(), catalogued(recs), set()
    months = "jan feb mar apr may jun jul aug sep oct nov dec".split()
    out = [f"% Awesome Agent Swarms: BibTeX of the {len(recs)} sources of the December 2026 selection.",
           f"% Generated by scripts/december_catalog.py from {FOLDER}/evidence.json; do not edit by hand.",
           "% A work that other BibTeX files of this repository already hold keeps the same key (the PACE revision among them),",
           "% so load this file instead of those entries, not next to them.", ""]
    for r in recs:
        m = ARXIV.search(r["url"])
        key = keys.get(m.group(1) if m else _address(r["url"])) or f"december-{r['id']}"
        assert key not in used, f"December BibTeX: two records under the key {key}"
        used.add(key)
        year, month, _ = r["date"].split("-")
        author = " and ".join("{" + tex(a) + "}" if a in ORGANISATIONS or " " not in a else tex(a) for a in r["authors"])
        fields = [("author", "{%s}" % author), ("title", "{{%s}}" % tex(r["title"])), ("year", "{%s}" % year),
                  ("month", months[int(month) - 1]), ("url", "{%s}" % r["url"])]
        if m:
            fields += [("archivePrefix", "{arXiv}"), ("eprint", "{%s}" % m.group(1))]
        else:
            host = urlsplit(r["url"]).netloc
            fields.append(("howpublished", "{Online, %s}" % tex(host[4:] if host.startswith("www.") else host)))
        doi = re.search(r"\bDOI (10\.\d{4,9}/[^\s,;]+)", r["locator"])
        if doi:
            fields.append(("doi", "{%s}" % doi.group(1)))
        when = F.date_text(r["date"], "en")
        if m:
            note = f"arXiv {r['version']}, {when}" if r.get("version") else when
        elif r.get("date_basis"):
            note = f"Dated by its Hacker News submission, {when}"
        else:
            note = f"{KINDS.get(r['kind'], ('', r['kind']))[1].capitalize()}, {when}"
        if r["id"] in known:
            day = known[r["id"]][1]
            note += "; same work as the record " + (f"added {F.date_text(day, 'en')}" if day else "already in the catalogue")
        fields.append(("note", "{%s}" % tex(note)))
        out += ["@misc{%s," % key] + [f"  {k} = {v}," for k, v in fields] + ["}", ""]
    return "\n".join(out)


def write_bib():
    with open(os.path.join(ROOT, BIB_PATH), "w", encoding="utf-8", newline="\n") as f:
        f.write(bibtex())
    return BIB_PATH


if __name__ == "__main__":
    print("wrote", write_bib())
