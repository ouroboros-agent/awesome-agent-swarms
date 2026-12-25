#!/usr/bin/env python3
"""Static checks of the Field edition (no browser): the two languages, the map against the catalogue, the outputs.

  python scripts/check_field.py              # exits 1 on any failure
  python scripts/check_field.py --out DIR    # also writes DIR/check_field.json
  python scripts/check_field.py --built DIR  # the outputs in DIR/site and DIR/delivery (build_site.py --out DIR, then
                                             # build_field.py --out DIR) instead of site/ and delivery/

Languages (field/ru.json, field/en.json): the same scenes, steps, paragraphs and sources; every source URL and linked
title the same; the same numbers in every step, source line and canvas label (thousands and decimal separators
normalised); no Cyrillic anywhere in English except the Russian name of the link back to Russian.
Map and scale: one point per primary URL, every point a catalogue record (19 October catalogue + the 12 November
additions, minus the constituents merged into their bundle card), the same points in both languages, English map text
free of Cyrillic; the scale scene's 99 records of the 3 October analytic corpus (median 7; 42 / 15 / 7 / 4), named
reported population sizes and never agents at once in its text, chart title and tooltip; the BibTeX
of the additions equal to what the builder writes. Research blocks: every work of a block has its card in both
languages and a catalogue record; a featured study has its comparison in paper/evidence-matrix.json, all six fields in
both languages with the same numbers; numbers are checked against the cards, scale statistics or readings cited in the paragraph; the figures
have up-to-date derivatives and known rights. Outputs: delivery/, site/<lang>/index.html and site/index.html equal a
fresh build (twice the same bytes); the address without a language is the English article itself, every page names its
address, its translation and its preview card, and those are files of the site at the domain in site/CNAME; the first
screen links to the paper's own page by its full title, with the PDF beside it; the contents
lead to every scene, research block and December comparison; the delivery files link to no other local file and load nothing from outside: their figures
are in the file as data, each with its size; a delivery file weighs at most 20 MiB (12 MiB is the aim); the page states
the 3 October date at the 99-of-153 statistic.

The contract of the outputs changed on 17 November 2026: until then a delivery file held no image at all and stayed
under 1.5 MB. Figures from the studies are part of the page now, so those two limits became the ones above; every
other check stayed.
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_field as F
import build_field_figures as FIGS
import field_research as RS
import scale_types as ST

RESULTS = []
CYR = re.compile(r"[А-Яа-яЁё]")


def ok(cond, name, detail=None):
    RESULTS.append({"check": name, "ok": bool(cond), "detail": detail})
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or detail is None else "  " + json.dumps(detail, ensure_ascii=False)[:700]))


def plain(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or ""))


def numbers(s, lang):
    """Every number in a text, as strings with '.' decimals and no thousands separators."""
    t = plain(s).replace("−", "-")
    t = re.sub(r"(?<=\d)[    ](?=\d{3}(?!\d))", "", t)          # 36 612, 1 024
    if lang == "en":
        t = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", t)                          # 36,612
    else:
        t = re.sub(r"(?<=\d),(?=\d{3}(?!\d)\s*[A-Za-z])", "", t)                # an English title quoted in Russian: «… to 1,024 Agents»
        t = re.sub(r"(?<=\d),(?=\d)", ".", t)                                  # 0,769
    return sorted(re.findall(r"\d+(?:\.\d+)?", t))


def walk(x, path=""):
    """(path, string) for every string in a nested structure."""
    if isinstance(x, dict):
        for k, v in x.items():
            yield from walk(v, f"{path}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from walk(v, f"{path}[{i}]")
    elif isinstance(x, str):
        yield path, x


def shape(x):
    if isinstance(x, dict):
        return {k: shape(v) for k, v in x.items()}
    if isinstance(x, list):
        return [shape(v) for v in x]
    return type(x).__name__


def texts_of_step(s):
    return [s.get("kick", ""), s.get("h2", ""), s.get("sign", "")] + s.get("p", []) + s.get("qs", []) + [plain(x.get("text", "")) + plain(x.get("rest", "")) for x in s.get("src", [])]


def check_languages():
    RU, EN = F.read_json("field", "ru.json"), F.read_json("field", "en.json")
    ok(shape(RU) == shape(EN), "ru/en content: identical structure (scenes, steps, paragraphs, sources, labels)")
    srcs = lambda C: [(x.get("url"), x.get("title")) for _, x in sources(C)]
    a, b = srcs(RU), srcs(EN)
    ok(a == b, f"ru/en: the same {sum(1 for u, _ in a if u)} source links and linked titles in the same places", [x for x in zip(a, b) if x[0] != x[1]][:5])
    bad = []
    pairs = [("hero.mode%d" % k, [m["mech"], m["meas"]] + [plain(x.get("rest", "")) for x in m["src"]], [n["mech"], n["meas"]] + [plain(x.get("rest", "")) for x in n["src"]])
             for k, (m, n) in enumerate(zip(RU["hero"]["modes"], EN["hero"]["modes"]))]
    A, B = RU["hero"]["aside"], EN["hero"]["aside"]
    pairs.append(("hero.aside", A["p"] + [A["h2"]] + [plain(x.get("rest", "")) for x in A["src"]], B["p"] + [B["h2"]] + [plain(x.get("rest", "")) for x in B["src"]]))
    pairs.append(("hero.copy", [RU["hero"]["eyebrow"], RU["hero"]["h2"], RU["hero"]["lead"]], [EN["hero"]["eyebrow"], EN["hero"]["h2"], EN["hero"]["lead"]]))
    pairs.append(("intro", [s for _, s in walk(RU["intro"])], [s for _, s in walk(EN["intro"])]))
    for file, fig in RU.get("figure_readings", {}).items():
        pairs.append((f"figure reading {file}", [v for _, v in walk(fig)], [v for _, v in walk(EN["figure_readings"][file])]))
    intro_links = lambda C: re.findall(r'href="([^"]+)"', " ".join(C["intro"]["p"]))
    ok(intro_links(RU) == intro_links(EN) and len(intro_links(RU)) == 3, "intro: the same three primary-source links")
    for sr, se in zip(RU["scenes"], EN["scenes"]):
        for st, (x, y) in enumerate(zip(sr["steps"], se["steps"])):
            pairs.append((f"scene{sr['id']}.step{st}", texts_of_step(x), texts_of_step(y)))
    for k in RU["labels"]:
        if k == "num":
            continue
        pairs.append((f"labels.{k}", [s for _, s in walk(RU["labels"][k])], [s for _, s in walk(EN["labels"][k])]))
    for name, x, y in pairs:
        nx = sorted(sum((numbers(t, "ru") for t in x), []))
        ny = sorted(sum((numbers(t, "en") for t in y), []))
        if nx != ny:
            bad.append({"where": name, "ru": nx, "en": ny})
    ok(not bad, f"ru/en: the same numbers in all {len(pairs)} steps, source lines and canvas label groups", bad[:6])
    cyr = [(p, s[:80]) for p, s in walk(EN) if CYR.search(s) and p != ".site.lang_title"]
    ok(not cyr, "en content: no Cyrillic except the Russian name of the link to the Russian page", cyr[:8])
    lat = [p for p, s in walk(RU["labels"]) if not CYR.search(s) and re.search(r"[a-z]{3}", s) and not re.search(r"(ScaleMAS|COLLABMEM|Moltbook|Agensh|Anthropic|OpenAI|Avalon|ParallACT|Mind Viruses|Music Lab|Minecraft|Swarm Scaling|Claude|GPT|Gemini|NARCBench|pull request|sharing|access|routing|provenance|conflict|retention|Sonnet|DeepMind|Y Combinator|YC|Microsoft|s³|Debate or Vote|Navier|J-Space|online SFT|Wiz|Wisconsin)", s)]
    ok(not lat, "ru labels: no untranslated English interface words", lat[:8])
    # The scale scene states the samples of data/scale-2026-11.json at its own date: the catalogue, the records with a
    # comparable configuration, the teams and the populations of experiments with their medians (an interval where the
    # sample holds bounds), and the teams at the three thresholds with the qualifiers of the largest ones in words.
    s = ST.stats()
    st1 = RU["scenes"][0]["steps"][1]["p"][0], EN["scenes"][0]["steps"][1]["p"][0]
    st2 = RU["scenes"][0]["steps"][2]["p"][0], EN["scenes"][0]["steps"][2]["p"][0]
    want1 = sorted(str(x) for x in [17, 2026, s["catalogue"], s["outcomes"]["C"], s["team"]["n"], s["society"]["n"]] + sorted(set(s["team"]["median"])) + sorted(set(s["society"]["median"])))
    want2 = sorted(str(s["team"]["at"][k]["sure"]) for k in ST.THRESHOLDS)
    ok("17&nbsp;ноября" in st1[0] and "17&nbsp;November" in st1[1] and all(sorted(numbers(x, l)) == want1 for x, l in zip(st1, ("ru", "en"))),
       f"scale statistic: dated 17 November in both languages, with the numbers of the two samples ({', '.join(want1)})", [sorted(numbers(st1[0], "ru")), want1])
    ok(all(sorted(numbers(x, l)) == want2 for x, l in zip(st2, ("ru", "en"))), f"scale thresholds: the teams at 10, 100 and 1,000 agents ({', '.join(want2)})", [numbers(st2[0], "ru"), want2])
    big = s["team"]["at"][1000]
    words = {"ru": ["ноль", "одного", "двух", "трёх", "четырёх", "пяти"], "en": ["none", "one", "two", "three", "four", "five"]}
    ok(big["bound"] == 0 and all(words[l][big["exact"]] in plain(x) and words[l][big["approximate"]] in plain(x) for x, l in zip(st2, ("ru", "en")))
       and ("приблизительн" in plain(st2[0]) and "approximate" in plain(st2[1])),
       f"scale thresholds: the teams of 1,000 or more are named with their qualifiers ({big['exact']} exact, {big['approximate']} approximate), and no threshold of 10,000 is claimed")
    ok(len(RU["labels"]["th"]) == len(EN["labels"]["th"]) == len(ST.THRESHOLDS) and set(RU["labels"]["s1q"]) == set(EN["labels"]["s1q"]) == {"~", ">", ">=", "pk", "to"},
       "scale labels: one label per threshold and a wording for every qualifier of a number, in both languages")
    # the thesis of the scale block repeats two of the thresholds: in digits, so that they are compared with the samples
    thesis = [next(b for b in RS.blocks(C) if b["id"] == "scale")["lead"][1] for C in (RU, EN)]
    need = [str(s["team"]["at"][k]["sure"]) for k in (100, 1000)]
    ok(all(all(n in numbers(x, l) for n in need) for x, l in zip(thesis, ("ru", "en"))),
       f"scale block: its thesis states the teams of 100 and of 1,000 agents or more as the samples count them ({', '.join(need)})", [numbers(thesis[0], "ru"), numbers(thesis[1], "en"), need])
    # Neither sample is a count of agents running at the same moment (a run may take turns): the statistic, its thresholds,
    # the chart title and the tooltip speak of the size of a group in one run, never of agents at once.
    conc = re.compile(r"at once|at the same time|concurrent|одновременн", re.I)
    scale = [(lang, t) for lang, C in (("ru", RU), ("en", EN))
             for t in C["scenes"][0]["steps"][1]["p"] + C["scenes"][0]["steps"][2]["p"] + [C["labels"]["s1agents"]] + C["labels"]["s1h"]]
    conc_hits = [(lang, plain(t)[:80]) for lang, t in scale if conc.search(plain(t))]
    ok(not conc_hits and "популяци" in plain(st1[0]) and "population" in plain(st1[1]),
       "scale statistic: sizes of groups in one run in both languages (text, thresholds, chart title, tooltip), not agents at once", conc_hits)


def sources(C):
    for k, m in enumerate(C["hero"]["modes"]):
        for x in m["src"]:
            yield f"hero.mode{k}", x
    for x in C["hero"]["aside"]["src"]:
        yield "hero.aside", x
    for sc in C["scenes"]:
        for st, s in enumerate(sc["steps"]):
            for x in s.get("src", []):
                yield f"scene{sc['id']}.step{st}", x


def check_map():
    recs, rules = F.catalogue_records()
    ru, en = F.map_rows("ru"), F.map_rows("en")
    base = F.read_json("updates", "2026-10-19", "catalogue.json")["works"]
    add, later = F.additions(), F.additions_later()
    n_expected = len(base) - len(rules["merged"]) + len(add) + len(later)
    ok(len(ru) == len(en) == n_expected == 329, f"map: {len(ru)} points = {len(base)} catalogue records − {len(rules['merged'])} merged constituents + {len(add)} additions of 12 November + {len(later)} of 17 November")
    ok([r[3:] for r in ru] == [r[3:] for r in en], "map: the same points, months, themes, links and fresh marks in both languages")
    urls = [r[5] for r in ru]
    prim = {r["urls"]["primary"] for r in recs}
    ok(len(set(urls)) == len(urls) and set(urls) <= prim, "map: one point per primary URL, every point a catalogue record")
    by = {r["id"]: r for r in recs}
    merged_ok = all(by[m["record"]].get("part_of") == m["into"] and by[m["record"]]["urls"]["primary"] == by[m["into"]]["urls"]["primary"] for m in rules["merged"])
    ok(merged_ok and len(rules["merged"]) == 8, "map: each merged record is a constituent with its bundle card's exact URL (8)")
    cyr = [(r[0][:50], r[1][:50], r[2]) for r in en if CYR.search(" ".join(map(str, r[:3])))]
    ok(not cyr, "map (en): titles, organisations and dates without Cyrillic", cyr[:6])
    fr = sum(r[6] for r in ru)
    ok(all((r[6] == 1) == F.is_fresh(F.effective_date(next(x for x in recs if x["urls"]["primary"] == r[5]), rules)) for r in ru),
       f"map: {fr} fresh points, each first public on or after 15 October 2026 by its catalogue date (or its checked display date)")
    ok(len(F.scale_snapshot_rows("ru")) == 99, "scale history: the snapshot of 3 October still computes (99 records, median 7; 42/15/7/4 asserted in the builder)")
    sc, s = F.scale_rows("ru"), ST.stats()
    ok(not ST.problems() and len(sc) == s["team"]["n"] + s["society"]["n"] == s["outcomes"]["C"] and sum(1 for r in sc if r[5] == 0) == s["team"]["n"],
       f"scale: {len(sc)} dots = {s['team']['n']} teams + {s['society']['n']} populations of experiments, typed in data/scale-2026-11.json and consistent with the catalogue", ST.problems()[:5])
    at = [s["team"]["at"][k]["sure"] for k in ST.THRESHOLDS]
    ok([F.scale_stats()["median"]] * 2 == s["team"]["median"] and [c for _, c in F.scale_stats()["th"]] == at,
       f"scale: the scene's median ({ST.median_text(s['team']['median'])}) and thresholds ({at}) are those of the teams, counted at the lower end of each number")
    by_id = {r["id"]: r for r in ST.rows()}
    qual = [(r[4], r[6]) for r in sc if (r[6] == "") != (by_id[r[4]]["q"] == "=") or r[0] != ST.lower(by_id[r[4]]) or (r[6] == "to") != (by_id[r[4]].get("upper") is not None)]
    ok(not qual and sum(1 for r in sc if r[6]) == sum(s[t]["n"] - s[t]["precision"]["exact"] for t in ST.DRAWN),
       f"scale: every dot whose number is approximate, a peak or a bound carries its qualifier into the tooltip ({sum(1 for r in sc if r[6])} dots)", qual[:5])
    ok(ST.summary()["all_switches"]["scenarios"] == 2 ** len(ST.doc()["scenarios"]["switches"]) * 2,
       f"scale: the chosen scenarios enumerate ({ST.summary()['all_switches']['scenarios']} = every package of {len(ST.doc()['scenarios']['switches'])} switches at both ends of the bounds)")
    for day, recs in (("2026-11-12", add), ("2026-11-17", later)):
        fp = os.path.join(ROOT, "updates", day, "references.bib")
        bib = open(fp, encoding="utf-8").read() if os.path.exists(fp) else ""
        keys = re.findall(r"^@misc\{([^,]+),", bib, re.M)
        ok(bib == F.bib_additions(day) and keys == [r["id"] for r in recs], f"bibtex: updates/{day}/references.bib has the {len(keys)} additions, as the builder writes them")


# Notes of the cataloguing work that must never reach a reader (map and scale tooltips), and a bare address as a title.
SERVICE = re.compile(r"[Nn]ot stated|[Nn]one stated|no affiliation|metadata|метадан|combined card|HTML title|multi-agent sections|LessWrong user|"
                     r"§|новостная статья|news article|not an institutional|\(blog\)|preprint title|also on |\(\d+ (?:автор|author)|организация\)|"
                     r"ведущий автор|lead author|\(Leibo\)|personal site|Independent author")
BARE = re.compile(r"^(?:https?://)?[a-z0-9-]+(?:\.[a-z0-9-]+)+/\S*$")


def check_display():
    """What a reader sees on hovering a dot (map, scale, labelled scale points): a title, a byline and (map) a date,
    with no cataloguing notes; the source corrections of 12 November held in the data and in the text."""
    recs, rules = F.catalogue_records()
    by_url = {r["urls"]["primary"]: r for r in recs if r["id"] not in {m["record"] for m in rules["merged"]}}
    for lang in F.LANGS:
        rows, sc, lm = F.map_rows(lang), F.scale_rows(lang), F.scale_landmarks(lang)
        items = [("map", r[0], r[1]) for r in rows] + [("scale", r[1], r[2]) for r in sc + lm]
        bad = [(k, t[:60], w[:60]) for k, t, w in items if not t.strip() or not w.strip() or SERVICE.search(t) or SERVICE.search(w) or BARE.match(t)]
        ok(not bad, f"{lang} tooltips: {len(items)} titles and bylines, none empty, a bare address or a cataloguing note", bad[:8])
        nod = [r[0][:60] for r in rows if r[2] == F.NO_DATE[lang] and not (rules["display"].get(by_url[r[5]]["id"]) or {}).get("no_date")]
        ok(not nod, f"{lang} map: 'no date' only where the source gives none ({sum(r[2] == F.NO_DATE[lang] for r in rows)} points, each with its reason)", nod[:6])
    # The source corrections of 12 November, as data
    RU, EN = F.read_json("field", "ru.json"), F.read_json("field", "en.json")
    fc = []
    for lang, C in (("ru", RU), ("en", EN)):
        rows, sc = F.map_rows(lang), F.scale_rows(lang)
        ordw = [r[1] for r in rows if "6cb7qd3RSkgnviCpf" in r[5]] + [plain(x.get("rest", "")) for _, x in sources(C) if "6cb7qd3RSkgnviCpf" in x.get("url", "")]
        fc.append((f"{lang} 3: Swarm Scaling without the uncertain Oxford attribution", ordw and not any("Oxford" in w or "Оксфорд" in w for w in ordw)))
        wt = [r[1] for r in rows if r[5].endswith("2610.00583")] + [r[2] for r in sc if r[4] == "worse-together"]
        fc.append((f"{lang} 9: Worse Together credited to the Anthropic Fellows, not the catalogue's bare 'Stanford University, Anthropic'", wt and all("Anthropic Fellows" in w for w in wt)))
        ag = [r for r in sc if r[4] == "agensh-1024"]
        fc.append((f"{lang} 1: Agensh on the scale at 1,024 agents, as in its label and text", ag and ag[0][0] == 1024 and ag[0][6] == ""))
        s2 = " ".join(plain(t) for st in C["scenes"][1]["steps"] for t in texts_of_step(st)).replace("\xa0", " ")
        fc.append((f"{lang} 1: scene 2 says Agensh did not measure token use", ("не считали" in s2 or "не сравнивали" in s2) if lang == "ru" else "not measured" in s2 or "does not compare" in s2))
        s5 = C["scenes"][4]["steps"]
        jt = " ".join(plain(t) for st in s5 for t in texts_of_step(st) if "J-Space" in t or "NARCBench" in t)
        fc.append((f"{lang} 8: J-Space reported as 86% against 33% of honest counterfactuals", "86" in jt and "33" in jt))
        inf = " ".join(plain(t) for st in s5 for t in st.get("p", []) if "надзир" in t or "oversee" in t)
        fc.append((f"{lang} 7: three oversight environments", ("трёх" in inf) if lang == "ru" else "three" in inf))
    bad = [n for n, c in fc if not c]
    ok(not bad, f"source corrections of 12 November held in data and text ({len(fc)} assertions)", bad)


def block_text(b):
    """Every piece of a block's connecting text: thesis, synthesis (paragraphs and list), further sections, bridge, heading."""
    S = [b["synth"]] if b.get("synth") else []
    S += b.get("more") or []
    return b["lead"] + [x for s in S for x in (s.get("p") or []) + (s.get("ol") or [])] + [b["bridge"], b["h2"]]


def check_research():
    RU, EN = F.read_json("field", "ru.json"), F.read_json("field", "en.json")
    known = RS.works()
    placed = RS.page_works(RU)
    cards = set(RS.cards("ru"))
    ok(placed == RS.page_works(EN) and set(placed) == cards and set(RS.cards("en")) == cards,
       f"research: every card of content/ ({len(cards)}) is placed in exactly one block, the same in both languages",
       {"not placed": sorted(cards - set(placed))[:8], "no card": sorted(set(placed) - cards)[:8]})
    ok([b["id"] for b in RS.blocks(RU)] == [b["id"] for b in RS.blocks(EN)] and [b["after"] for b in RS.blocks(RU)] == sorted(b["after"] for b in RS.blocks(RU)),
       "research: the same blocks in both languages, in page order (" + ", ".join(f"{b['id']} after scene {b['after']}" for b in RS.blocks(RU)) + ")")
    s = ST.stats()
    # numbers the scale block and the summary may state besides those of the cards: the counts of the scale source (the
    # outcomes, the two samples, their medians) and the dated snapshot of 3 October (153 records, 99 sizes, median 7)
    stats_numbers = {str(x) for x in [s["catalogue"], 153, 99, 7] + list(s["outcomes"].values()) + [s[k]["n"] for k in ST.DRAWN] + [m for k in ST.DRAWN for m in s[k]["median"]]
                     + [s["team"]["at"][k]["sure"] for k in ST.THRESHOLDS]}
    # December publications have bilingual entries in the rendered reading list.
    # Their numbers may only support a paragraph that links to that exact entry.
    readings = {r["id"]: r for r in F.read_json("updates", "2026-12-22", "evidence.json")}
    page_numbers = {l: set(sum((numbers(RS.cards(l)[w]["lead"] + " " + RS.cards(l)[w]["body"], l) for w in placed), [])) | stats_numbers for l in F.LANGS}
    for br, be in zip(RS.blocks(RU), RS.blocks(EN)):
        name = f"block {br['id']}"
        ids, flds = RS.block_works(br), RS.fields_of(br)
        ok(ids == RS.block_works(be) and flds == RS.fields_of(be) and all(k in RU["rui"]["dl"] and k in EN["rui"]["dl"] for k in flds),
           f"{name}: the same {len(ids)} works and the same comparison fields in both languages")
        miss = [(l, w) for l in F.LANGS for w in ids if w not in RS.cards(l) or not RS.cards(l)[w]["lead"] or not RS.cards(l)[w]["body"]]
        ok(not miss, f"{name}: every work has a card with a lead and a body in content/ru and content/en", miss[:6])
        ok(all(w in known and known[w]["urls"].get("primary") for w in ids), f"{name}: every work is a record of the current catalogue with a primary address")
        bad = []
        for fw in br.get("works", []):
            r = RS.reader(fw["id"])
            if not r or any(not (r.get(l) or {}).get(k) for l in F.LANGS for k in flds):
                bad.append((fw["id"], "a field is missing"))
            elif sorted(sum((numbers(r["ru"][k], "ru") for k in flds), [])) != sorted(sum((numbers(r["en"][k], "en") for k in flds), [])):
                bad.append((fw["id"], "numbers differ between languages"))
            if fw.get("fig") and fw["fig"] not in [f[0] for f in RS.cards("ru")[fw["id"]]["figs"]]:
                bad.append((fw["id"], "its figure is not a figure of the card"))
        if br.get("works"):
            ok(not bad, f"{name}: each of the {len(br['works'])} featured studies has its comparison in paper/evidence-matrix.json, six fields, both languages, same numbers", bad)
        # Check each paragraph against the block’s cards and any directly cited reading, in its own language.
        # A block marked "numbers": "page" (the scale block, the summary) may also use numbers of the other cards on the
        # page and of the typed scale sample.
        stray = []
        for lang, b in (("ru", br), ("en", be)):
            have = page_numbers[lang] if b.get("numbers") == "page" else set(sum((numbers(RS.cards(lang)[w]["lead"] + " " + RS.cards(lang)[w]["body"], lang) for w in ids), []))
            for text in block_text(b):
                refs = re.findall(r'href="#dec-source-([^"]+)"', text)
                cited = {n for ref in refs for n in numbers(readings[ref][lang], lang)}
                stray += [(lang, n) for n in sorted(set(numbers(text, lang)) - have - cited)]
        scope = "a card of the page or the typed scale sample" if br.get("numbers") == "page" else "a card of the block"
        ok(not stray, f"{name}: every number is in {scope}, or a reading linked from that paragraph", stray)
        if br["id"] == "org":
            # the block names COMPASS, a work it holds as a row of its related-work list: the sizes come from that row
            row = {l: next((r[3] for pg in (b.get("related") or []) for r in RS.related_rows(l, pg) if "2609.28247" in r[1]), "") for l, b in (("ru", br), ("en", be))}
            ok(all({"32", "64", "1024"} <= set(numbers(row[l], l)) for l in row) and all("COMPASS" in " ".join(block_text(b)) for b in (br, be)),
               f"{name}: the flock sizes its text gives for COMPASS (trained on 32 and 64, tested up to 1,024) are stated by the COMPASS row of its related-work list, in both languages",
               {l: numbers(row[l], l) for l in row})
        nr, ne = (sorted(sum((numbers(x, l) for x in block_text(b)), [])) for l, b in (("ru", br), ("en", be)))
        ok(nr == ne, f"{name}: the same numbers in the connecting text of both languages", [nr, ne] if nr != ne else None)
        links = sorted({w for b in (br, be) for x in block_text(b) for w in re.findall(r'href="#w-([^"]+)"', x)} - set(placed))
        ok(not links, f"{name}: every card its text links to is on the page", links)
        for part in br.get("parts", []):
            if part["type"] == "scale":
                ex = [w for v in list(part["types"].values()) + list(part["outcomes"].values()) for w in v["ex"]]
                typed = {r["id"]: (r["outcome"], r["type"]) for r in ST.rows()}
                wrong = [(k, w) for k, v in part["types"].items() for w in v["ex"] if typed.get(w) != ("C" if k in ST.DRAWN else "O", k)]
                wrong += [(k, w) for k, v in part["outcomes"].items() for w in v["ex"] if (typed.get(w) or ("",))[0] != k]
                ok(set(part["types"]) == set(ST.ORDER) and set(part["outcomes"]) == {"X", "U", "E"} and not wrong and all(w in placed for w in ex),
                   f"{name}: the table lists all {len(ST.ORDER)} kinds of number and the outcomes X, U, E, so its rows add up to the catalogue; each example is typed as its row says and has its card on the page", wrong[:5])
                be_part = next(p for p in be["parts"] if p["type"] == "scale")
                ok([v["ex"] for v in part["types"].values()] == [v["ex"] for v in be_part["types"].values()] and [v["ex"] for v in part["outcomes"].values()] == [v["ex"] for v in be_part["outcomes"].values()],
                   f"{name}: the same examples in the table of both languages")
        words = {l: len(plain(" ".join(b["lead"] + [x for x in block_text(b)[len(b["lead"]):-2]] + [RS.cards(l)[w["id"]]["lead"] for w in b.get("works", [])])).split()) for l, b in (("ru", br), ("en", be))}
        print(f"     {name}: main prose (thesis, featured results, connecting text) {words['ru']} words in Russian, {words['en']} in English")
    probs = FIGS.problems()
    figs = RS.used_figures(RU)
    ok(not probs, f"figures: {len(figs)} derivatives (figures of the cards and the survey's six charts in two languages), each up to date in assets/field/figures/", probs[:6])
    reg = RS.figure_registry()
    base = lambda f: re.sub(r"_(ru|en)_dark\.png$", "_dark.png", f)
    norights = [f for f in figs if not (reg.get(base(f)) or {}).get("rights")]
    ok(not norights, "figures: each has a registry record with its rights (data/figures.json, data/figures-2026-11.json)", norights)
    cap = [(l, w, f[0]) for l in F.LANGS for b in RS.blocks(F.read_json("field", f"{l}.json")) for w in RS.block_works(b) for f in RS.cards(l)[w]["figs"] if not f[1] or not f[2]]
    cap += [(l, "chart", f[0]) for l in F.LANGS for f in RS.chart_figs(l) if not f[1] or not f[2]]
    ok(not cap and len(RS.chart_figs("ru")) == len(RS.chart_figs("en")) == 6, "figures: each has a caption and a credit in both languages; the six charts of the 3 October snapshot are there", cap[:6])
    ok(len(RS.timeline("ru")) == len(RS.timeline("en")) >= 70, f"chronicle: {len(RS.timeline('ru'))} dated events in both languages, the last ones of November 2026")


# What could load something: an image is allowed in a delivery file only as data inside the file (checked apart).
LOADERS = re.compile(r"""<link\b[^>]*\brel=["']?stylesheet|<script\b[^>]*\bsrc=|<iframe\b|<video\b|<audio\b|<source\b|<object\b|<embed\b|@import|\bfetch\s*\(|XMLHttpRequest|\bimport\s*\(|WebSocket|sendBeacon|EventSource|\burl\(\s*["']?(?!data:)""", re.I)
MIB = 1024 * 1024
AIM, LIMIT = 12 * MIB, 20 * MIB
BUILT = ROOT        # where site/ and delivery/ are; --built DIR names another place


def check_outputs():
    paper = open(os.path.join(ROOT, "paper", "index.html"), encoding="utf-8").read()
    paper_link = (re.search(r'<link rel="canonical" href="([^"]+)"', paper).group(1), html.unescape(re.search(r'<meta name="citation_title" content="([^"]+)"', paper).group(1)))
    for lang in F.LANGS:
        d1, d2 = F.page(lang, site=False), F.page(lang, site=False)
        s1 = F.page(lang, site=True)
        ok(d1 == d2, f"{lang}: two renders give the same bytes")
        p = os.path.join(BUILT, "delivery", F.DELIVERY[lang])
        cur = open(p, encoding="utf-8").read() if os.path.exists(p) else None
        ok(cur == d1, f"{lang}: delivery/{F.DELIVERY[lang]} is up to date with field/ and the catalogue")
        sp = os.path.join(BUILT, "site", lang, "index.html")
        ok(os.path.exists(sp) and open(sp, encoding="utf-8").read() == s1, f"{lang}: site/{lang}/index.html is up to date (the Field page, not the survey)")
        ok(len(re.findall(r"<h1\b", d1)) == 1 and '<h1 id="intro-title">' in d1 and '<h2>' + F.read_json('field', f'{lang}.json')['hero']['h2'] in d1,
           f"{lang}: one research H1 and a hero H2")
        ok(all(f'id="s{sc}-{st}"' in d1 for sc, st in [(0, 1), (3, 6), (5, 5), (7, 0)]), f"{lang}: portable deep anchors")
        C = F.read_json("field", f"{lang}.json")
        for file, origin in C.get("figure_sources", {}).items():
            fig = re.search(r'<figure[^>]+id="' + re.escape(RS.fig_id(file)) + r'"[^>]*>(.*?)</figure>', d1, re.S)
            ok(bool(fig and f'href="{origin}"' in fig[1]), f"{lang}: {file} links to the credited version")
        card = re.search(r'<details class="w" id="w-worse-together">(.*?)</details>', d1, re.S)
        ok(bool(card and all(n in card[1] for n in ('94–99%', '47–67%', '73%', '62%', 'MAMUBench')) and '<a href="#w-worse-together">' in d1),
           f"{lang}: the ordering episode opens the card with the within-team and replay results")
        own = RS.local_ids(C)
        ids = re.findall(r'\sid="([^"]+)"', d1)
        dup = sorted({i for i in ids if ids.count(i) > 1})
        ok(not dup and all(i in ids for i in own), f"{lang}: every id on the page is unique; the {len(own)} addresses of the research blocks (blocks, works, figures) are there", dup[:8])
        for name, t, pdf in (("site page", s1, "../" + F.PDF), ("delivery", d1, F.BASE + F.PDF)):
            first = re.search(r'<section class="intro".*?</section>', t, re.S).group(0)
            links = [(h, plain(x)) for h, x in re.findall(r'<a\b[^>]*\bhref="([^"]*)"[^>]*>(.*?)</a>', first, re.S)]
            ok(paper_link in links and pdf in [h for h, _ in links], f"{lang} {name}: the first screen links to the paper's page by its full title, and to its PDF", links)
        december = [i for i in ids if i == "december" or i.startswith("dec-")]
        fwd = re.search(r"var m=(\{.*?\});", s1)
        ok(bool(fwd) and set(json.loads(fwd.group(1))) == set(own) | set(december), f"{lang} site page: the forward to the dated survey leaves exactly the page's own addresses here")
        toc = re.search(r'<details class="toc".*?</nav></details>', s1, re.S)
        goes = set(re.findall(r'href="#([^"]+)"', toc.group(0))) if toc else set()
        heads = re.findall(r'<section class="dec[^"]*" id="([^"]+)"', s1)
        want = {f"s{n}" for n in range(8)} | {"r-" + b["id"] for b in RS.blocks(C)} | set(heads)
        ok(heads and goes >= want and goes <= set(ids), f"{lang}: the contents lead to every scene, research block and December comparison ({len(goes)} places)", sorted((want - goes) | (goes - set(ids))))
        refs = re.findall(r"""\b(?:href|src)\s*=\s*["']([^"']*)["']""", d1)
        local = [r for r in refs if not r.startswith(("https://", "http://", "data:", "#"))]
        ok(not local, f"{lang} delivery: no link to another local file ({len(refs)} links, all https, data: or in-page)", local[:5])
        ok(not LOADERS.search(d1), f"{lang} delivery: loads nothing from outside (no external script, style, frame, media, fetch or socket)", (LOADERS.search(d1) or [None])[0])
        imgs = re.findall(r"<img\b[^>]*>", d1)
        emb = [i for i in imgs if re.search(r'\ssrc="data:image/webp;base64,[A-Za-z0-9+/=]+"', i) and re.search(r'\swidth="\d+"', i) and re.search(r'\sheight="\d+"', i) and re.search(r'\salt="[^"]{12,}"', i)]
        shown = [i for i in imgs if "fvImg" not in i]        # the viewer's own picture has no source until a figure is opened
        ok(len(shown) == len(RS.used_figures(C, lang)) and len(emb) == len(shown) and len(imgs) == len(shown) + 1,
           f"{lang} delivery: its {len(shown)} figures are in the file as data, each with its size and a description")
        size = len(d1.encode())
        ok(size <= LIMIT, f"{lang} delivery: {size} bytes = {size / MIB:.2f} MiB (limit 20 MiB" + ("" if size <= AIM else "; above the 12 MiB aim") + ")")
        simgs = [i for i in re.findall(r"<img\b[^>]*>", s1) if "fvImg" not in i]
        lazy = [i for i in simgs if 'loading="lazy"' in i and re.search(r'\ssrc="\.\./assets/field/figures/[^"]+\.webp"', i) and re.search(r'\swidth="\d+"', i) and re.search(r'\sheight="\d+"', i)]
        ok(len(simgs) == len(shown) and len(lazy) == len(simgs), f"{lang} site page: its {len(simgs)} figures are local files loaded lazily, each with its size")
        site_refs = [r for r in re.findall(r"""\b(?:href|src)\s*=\s*["']([^"']*)["']""", s1) if not r.startswith(("https://", "http://", "data:", "#"))]
        miss = [r for r in site_refs if not os.path.exists(os.path.normpath(os.path.join(BUILT, "site", lang, r.split("#")[0])))]
        ok(site_refs and not miss, f"{lang} site page: its repository links exist ({', '.join(sorted(set(r.split('#')[0] for r in site_refs)))})", miss)
        if lang == "en":
            vis = re.sub(r"<script\b.*?</script>|<style\b.*?</style>", "", d1, flags=re.S)
            ok(not CYR.search(vis) and not CYR.search(d1), "en delivery: no Cyrillic in the file (markup, data, labels, script)")


def check_addresses():
    """The site's own addresses: what a reader, a crawler and a link preview find at the domain, at /en/ and at /ru/."""
    site = os.path.join(BUILT, "site")
    text = {k: open(p, encoding="utf-8").read() if os.path.exists(p) else "" for k, p in
            (("", os.path.join(site, "index.html")), *((l, os.path.join(site, l, "index.html")) for l in F.LANGS))}
    root, ids = text[""], lambda t: re.findall(r'\sid="([^"]+)"', t)
    ok(root == F.page("en", site=True, root=True), "site/index.html is up to date")
    ok(ids(root) == ids(text["en"]) and '<h1 id="intro-title">' in root, "the address without a language is the English article itself, with every address of /en/")
    refs = [r.split("#")[0] for r in re.findall(r"""\b(?:href|src)\s*=\s*["']([^"']*)["']""", root) if not r.startswith(("https://", "http://", "data:", "#"))]
    miss = sorted({r for r in refs if r.startswith("../") or not os.path.exists(os.path.join(site, r))})
    ok(refs and not miss, f"site/index.html: its {len(set(refs))} files are under site/, by relative paths", miss)
    ok('href="ru/index.html" hreflang="ru"' in root and 'href="../ru/index.html" hreflang="ru"' in text["en"] and 'href="../en/index.html" hreflang="en"' in text["ru"],
       "each page has a plain link to the other language")
    for k, t in text.items():
        lang, name = k or "en", f"/{k}/" if k else "/"
        meta = dict(re.findall(r'<meta (?:property|name)="([^"]+)" content="([^"]*)"', t))
        alt = dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', t))
        ok(f'<link rel="canonical" href="{F.BASE}{lang}/">' in t and alt == {"en": F.BASE + "en/", "ru": F.BASE + "ru/", "x-default": F.BASE + "en/"} and "noindex" not in t,
           f"{name}: canonical address and translations", alt)
        ok(meta.get("og:url") == f"{F.BASE}{lang}/" and meta.get("og:image") == F.BASE + F.OG_IMAGE and meta.get("twitter:card") == "summary_large_image"
           and all(len(meta.get(m, "")) > 12 for m in ("og:title", "og:description", "og:image:alt", "description")), f"{name}: preview card", meta)
    png = os.path.join(site, F.OG_IMAGE)
    head = open(png, "rb").read(24) if os.path.exists(png) else b""
    ok(head[:8] == b"\x89PNG\r\n\x1a\n" and (int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")) == (1200, 630), "the preview picture is a PNG of the size the pages name")
    ok(os.path.exists(os.path.join(site, F.PDF)), f"site/{F.PDF}: the report the first screen links to is there")
    cname = os.path.join(site, "CNAME")
    ok(os.path.exists(cname) and open(cname, encoding="utf-8").read() == F.DOMAIN + "\n", f"site/CNAME: {F.DOMAIN}")


if __name__ == "__main__":
    if "--built" in sys.argv:
        BUILT = os.path.abspath(sys.argv[sys.argv.index("--built") + 1])
    check_languages()
    check_map()
    check_display()
    check_research()
    check_outputs()
    check_addresses()
    fails = [r for r in RESULTS if not r["ok"]]
    print(f"\n{len(RESULTS) - len(fails)} passed, {len(fails)} failed")
    if "--out" in sys.argv:
        out = sys.argv[sys.argv.index("--out") + 1]
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "check_field.json"), "w", encoding="utf-8") as f:
            json.dump(RESULTS, f, ensure_ascii=False, indent=1)
    sys.exit(1 if fails else 0)
