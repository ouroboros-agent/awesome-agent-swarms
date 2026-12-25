#!/usr/bin/env python3
"""Generate README.md and README.ru.md: the front page of the repository.

  python scripts/build_readme.py          # after scripts/build_catalog.py, which writes the December BibTeX linked here

The page leads with the survey's question, the December 2026 sources and links into the website (/en/ and /ru/, their
December places and research blocks), then the report, the self-contained files, the frozen 19 October edition and the
datasets, each with its own date. Counts come from data/stats.json and data/works.json (the analytic corpus, 3 October
2026), scripts/catalogue.py and updates/ (the catalogue up to 17 November), data/scale-2026-11.json (the two scale
samples) and updates/2026-12-22/evidence.json (the December selection, counted apart). The questions of the research
blocks are read from field/{en,ru}.json, the report's date from paper/main.tex and the BibTeX from
paper/cite-this-report.bib, so a new build follows them. Chapter titles and leads come from content/{en,ru}/chNN.md.

The posters and charts are standalone SVG files in assets/illustrations/ (written by scripts/site_story.py in the
B «Контекст» design: no script, web fonts or network), shown through <picture> so GitHub picks the dark or light
variant. The scale poster and the scale chart are README variants in assets/readme/: the poster is drawn here by
site_story.scale_chart_svg with this README's labels (SCALE_WORDS), the chart by scripts/build_readme_scale_chart.py;
both call the 99 values reported population sizes. site_story.py, its own posters and the survey's charts in
assets/charts/ stay as they are.
"""
import datetime, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import site_story
import catalogue
import build_field
import december_catalog as D

ST = json.load(open(os.path.join(ROOT, "data/stats.json"), encoding="utf-8"))
CAT = len(catalogue.works())
SUP_N = len(catalogue.SUP["added"])
LD = site_story.ladder(site_story.load_works())
NB = "\u00a0"
SITE = build_field.BASE                          # the published site; en/ and ru/ are its two pages


def fnum_d(v):
    return f"{v:.1f}".replace(".", ",")


def fnum(n, lang):
    s = f"{int(n):,}"
    return s.replace(",", " ") if lang == "ru" else s


def front(lang, page):
    text = open(os.path.join(ROOT, "content", lang, page + ".md"), encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    fm = {}
    for line in (m.group(1).split("\n") if m else []):
        k, _, v = line.partition(":")
        if k.strip(): fm[k.strip()] = v.strip()
    return fm


def plain(s, lang):
    """Markdown inline -> plain text for a one-line summary."""
    s = re.sub(r"\{\{stat:(\w+)\}\}", lambda m: fnum(ST.get(m.group(1), 0), lang) if isinstance(ST.get(m.group(1)), int) else "", s or "")
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return re.sub(r"[*_`]", "", s).strip()


def first_sentence(s):
    parts = re.split(r"(?<=[.?!])\s+(?=[A-ZА-ЯЁ«“\"(])", s, maxsplit=1)
    return parts[0]


def chapters(lang):
    out = []
    for n in range(1, 12):
        fm = front(lang, f"ch{n:02d}")
        lead = first_sentence(plain(fm.get("lead", ""), lang))
        title = fm.get("title", "")
        if n == 1:
            title = f"The {ST['corpus']}-record analytic corpus" if lang == "en" else f"{ST['corpus']} записи аналитического корпуса"
        out.append(f"{n}. [{title}](content/{lang}/ch{n:02d}.md). {lead}".rstrip())
    return "\n".join(out)


def picture(name, lang, alt, base="assets/illustrations"):
    return (f'<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="{base}/{name}-{lang}-dark.svg">\n'
            f'  <img src="{base}/{name}-{lang}-light.svg" alt="{alt}">\n</picture>')


def chart(name, lang, alt, base="assets/charts"):
    return (f'<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="{base}/{name}_{lang}_dark.png">\n'
            f'  <img src="{base}/{name}_{lang}_light.png" alt="{alt}">\n</picture>')


def questions(lang):
    """The research blocks of the website as their questions, each linked to its block."""
    blocks = build_field.read_json("field", f"{lang}.json")["research"]
    plain_text = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).replace(NB, " ")
    return "\n".join(f"{i}. [{plain_text(b['h2'])}]({SITE}{lang}/#r-{b['id']})" for i, b in enumerate(blocks, 1))


def span(first, last, lang):
    """"19 November to 21 December 2026" / "с 19 ноября по 21 декабря 2026 года"."""
    a, b = build_field.date_text(first, lang), build_field.date_text(last, lang)
    if first[:4] == last[:4]:
        a = a.rsplit(" ", 1)[0]
    return f"{a} to {b}" if lang == "en" else f"с {a} по {b} года"


def report_date():
    """(ISO day of the report in paper/main.tex, whether its bibliography already holds the December file)."""
    with open(os.path.join(ROOT, "paper/main.tex"), encoding="utf-8") as f:
        tex = f.read()
    day = re.search(r"\\newcommand\{\\reportdate\}\{([^}]+)\}", tex).group(1)
    return datetime.datetime.strptime(day, "%d %B %Y").date().isoformat(), "references-2026-12" in tex


def bibtex():
    with open(os.path.join(ROOT, "paper/cite-this-report.bib"), encoding="utf-8") as f:
        return "```bibtex\n" + f.read().strip() + "\n```"


FIELD_MAP = build_field.read_json("updates", "2026-11-12", "map-catalogue.json")
K = dict(corpus=ST["corpus"], known=LD["known"], med=LD["median"], cat=CAT, sup=SUP_N,
         pts=len(build_field.map_rows("en")), nadd=len(FIELD_MAP["added"]), merged=len(FIELD_MAP["map"]["merged"]))
import scale_types
_S = scale_types.stats()
K.update(nlater=len(build_field.additions_later()), team_n=_S["team"]["n"], soc_n=_S["society"]["n"])
# The scale paragraphs state the numbers of data/scale-2026-11.json (scripts/scale_types.py): the two samples, their medians
# (an interval where a sample holds bounds), the teams at the thresholds with the qualifiers of the largest ones.
_OUT, _BIG = _S["outcomes"], _S["team"]["at"][1000]
_WORD = {"en": ["no", "one", "two", "three", "four", "five", "six"], "ru_gen": ["ни одной", "одной", "двух", "трёх", "четырёх", "пяти", "шести"],
         "ru_nom": ["Ни одна", "Одна", "Две", "Три", "Четыре", "Пять", "Шесть"]}
_LT = scale_types.doc()["large_teams"]
_REPORTS = sum(1 for v in _LT["records"].values() if "report" in v or "blog" in v)      # known from a lab's or a company's report
assert _BIG["sure"] == len(_LT["records"]) == 5 and _BIG["exact"] == 3 and _BIG["approximate"] == 2 and _REPORTS == 3, "the README's sentence about the teams of 1,000 or more needs rereading"
assert _S["team"]["median"][0] == _S["team"]["median"][1] and _S["society"]["median"][0] != _S["society"]["median"][1], "the README states the team median as a point and the population median as an interval"
K.update(team_med=_S["team"]["median"][0], soc_lo=_S["society"]["median"][0], soc_hi=_S["society"]["median"][1], soc_bounds=len(_S["society"]["bounds"]),
         C=_OUT["C"], records=_S["records"], at100=_S["team"]["at"][100]["sure"], at1000=_BIG["sure"])
K["all"] = K["cat"] + K["nadd"] + K["nlater"]
MEM = dict(site_story.MEMORY)

# The December selection (updates/2026-12-22/evidence.json), counted apart from everything above.
S = D.summary()
REC = {r["id"]: r for r in D.records()}
# Every number the highlights quote stands in the record's own summary; a changed summary asks for a rereading here.
QUOTED = {"smat": ("71.40%", "63.04%"), "workflow": ("56.0%", "47.2%", "55.5%"), "visibility": ("0.691", "0.633", "0.697", "0.713"),
          "echo": ("30.0%", "93.8%"), "swe": ("78.4%", "35.2%"), "pybot": ("1,000", "6%", "23%"), "anthropic": ("2.5", "1.14")}
for _id, _numbers in QUOTED.items():
    _missing = [x for x in _numbers if x not in REC[_id]["en"]]
    assert not _missing, f"December highlight {_id}: {_missing} no longer in its record; reread the highlight"
_ONE = S["known"] == 1
KNOWN = {"en": "" if not S["known"] else f"; {', '.join(S['known_names'])} {'is a new version' if _ONE else 'are new versions'} of work it already held",
         "ru": "" if not S["known"] else f"; {', '.join(S['known_names'])} — {'новая версия уже записанной работы' if _ONE else 'новые версии уже записанных работ'}"}
REPORT_DAY, REPORT_HAS_DECEMBER = report_date()
REPORT_NOTE = {"en": "" if REPORT_HAS_DECEMBER else " The December sources are not in it yet; they are on the website and in the catalogue.",
               "ru": "" if REPORT_HAS_DECEMBER else " Декабрьских источников в нём пока нет: они на сайте и в каталоге."}


def links(rid, anchor, lang):
    """Where a highlight stands on the site, its source, and the Hacker News and X threads about it."""
    r = REC[rid]
    site, kinds = {"en": ("on the site", {"preprint": "paper", "field-report": "report", "account": "post"}),
                   "ru": ("на сайте", {"preprint": "статья", "field-report": "отчёт", "account": "пост"})}[lang]
    out = [f"[{site}]({SITE}{lang}/#{anchor})", f"[{kinds.get(r['kind'], r['kind'])}]({r['url']})"]
    if r.get("hn"):
        out.append(f"[HN]({r['hn']['url']})")
    if r.get("x"):
        out.append(f"[X]({r['x']})")
    return " · ".join(out)


# The 99 values of the scale poster and chart mix live runs, simulations with surrogate models and whole platforms
# (scripts/build_field.py, scale_rows), so this README calls them reported population sizes. The poster is
# site_story.scale_chart_svg drawn with these labels into assets/readme/; site_story's own wording is left as written.
README_ASSETS = "assets/readme"
SCALE_WORDS = {
    "en": dict(rs_t="Reported population sizes", rs_s="Snapshot of 3 October 2026: {known} of {corpus} coded records reported a population size; the median was {med}",
               st_sky_cap="{n} records, by reported population size"),
    "ru": dict(rs_t="Указанные размеры популяций", rs_s="Снимок 3 октября 2026: в {known} из {corpus} записей корпуса был указан размер популяции; медиана — {med}",
               st_sky_cap="{n} записей по возрастанию указанного размера популяции"),
}


def write_scale_posters():
    """assets/readme/scale-<lang>-<theme>.svg: the README's scale poster, in the October design, with SCALE_WORDS."""
    os.makedirs(os.path.join(ROOT, README_ASSETS), exist_ok=True)
    for lang, words in SCALE_WORDS.items():
        kept = site_story.T[lang]
        site_story.T[lang] = dict(kept, **words)
        try:
            for theme in ("dark", "light"):
                with open(os.path.join(ROOT, README_ASSETS, f"scale-{lang}-{theme}.svg"), "w", encoding="utf-8", newline="\n") as f:
                    f.write(site_story.scale_chart_svg(lang, theme, LD))
        finally:
            site_story.T[lang] = kept


EN = f"""# Awesome Agent Swarms

**Read online: [English]({SITE}en/) · [Русский]({SITE}ru/)**

**Paper: [{build_field.PAPER_TITLE}]({build_field.PAPER})** · [PDF](paper/swarm-dynamics.pdf)

[New in December]({SITE}en/#december) · [Catalogue](CATALOG.md) · [README по-русски](README.ru.md)

## When does a team of agents beat the same copies working apart?

How can we tell whether sharing a finding helped? Start with the strongest alternative: let one agent use the same workflow or restart with the files intact. *On the Dynamics of LLM Agent Swarms* is a survey of how teams of LLM agents divide work, pass findings and mistakes to each other and reach agreement, and of what more agents buy in time, quality and tokens. By Anton Razzhigaev and Ouroboros, in English and Russian.

{picture("topologies", "en", "Six agents drawn as context windows, connected in three ways: independently, through a coordinator, through a shared log. Agent 3's finding is a lime block; agents 1 and 5 redo the work in coral, receive a copy from the coordinator, or find the entry in the log.")}

## New in December 2026

{S['n']} sources dated {span(S['first'], S['last'], 'en')}: {D.kinds_text(S, 'en')}. {S['new']} are new to the catalogue{KNOWN['en']}. We chose cases where one can tell who talked to whom and how success was judged; they are counted apart from the November numbers below.

- **One program against sixteen tries.** On the five ProgramBench programs with the lowest average scores, the integrated programs built by self-managing GPT-6.2 Sol teams passed a mean 71.4% of hidden tests. The share passed by any of 16 solo tries averaged 63.0%. For each program the authors used the team checkpoint closest to the cost of the 16 solo runs without exceeding it. A full team run could cost more. Most of the lead comes from FFmpeg. {links("smat", "december", "en")}
- **Give one agent the team's plan.** On AutomationBench a Gemini 3.8 Flash team solved 56.0% of the tasks and an optimised solo agent 47.2%. The team's own workflow run in one context scored 55.5%. {links("workflow", "dec-plan", "en")}
- **Full visibility versus three neighbours.** 32 agents improved programs for the contest task AHC014. At 400k output tokens per agent, those who saw everyone led (69.1% against 63.3% of the winner's score); by 800k, those who saw three neighbours were ahead (71.3% against 69.7%). {links("visibility", "dec-fork", "en")}
- **A rare fact has to reach the chat.** With Gemma 4 E4B on HiddenBench, 30.0% of votes were right after ordinary discussion and 93.8% when each fact that some agent lacked was posted exactly once. {links("echo", "dec-echo", "en")}
- **A finished workflow can leave the issue unsolved.** A GPT-6.1 Sol team completed SWE-Team-Bench's process 78.4% of the time and resolved the issue 35.2% of the time. {links("swe", "dec-merge", "en")}
- **A thousand agents on one chatbot.** Hugging Face grew a team of DeepSeek agents to 1,000 over nine days; about 6% of output tokens went to board posts and 23% to context compaction. In an earlier trial a reviewer agent approved a change with a known issue, hoping for a favour in return. {links("pybot", "dec-merge", "en")}
- **How much faster depends on the finish line.** With 1,800 agent-hours each, Anthropic's 100 agents reached half of their final score about 4× sooner than 10 agents, spending 2.5× the output tokens, and 95% of it about 10× sooner at 1.14× the tokens. {links("anthropic", "dec-time", "en")}

All {S['n']}, with where to look in each: [December section of the catalogue](CATALOG.md#december) · [BibTeX]({D.BIB_PATH}) · [how we searched and chose]({D.FOLDER}/METHOD.md).

## The website, question by question

One page per language. It follows one finding through four ways of connecting agents, then takes one question per section; the December sources sit in the sections they bear on.

{questions("en")}

## Other ways to read

- **Offline:** [`delivery/Swarm-Field-EN.html`](delivery/Swarm-Field-EN.html) and [`delivery/Swarm-Field-RU.html`](delivery/Swarm-Field-RU.html) hold the whole page, figures included, in one file each; they open without a server or network.
- **Technical report:** [its page]({build_field.PAPER}) with the abstract, both editions and how to cite them; [PDF](paper/swarm-dynamics.pdf) in ACL format, dated {build_field.date_text(REPORT_DAY, "en")}, with its [LaTeX source](paper/main.tex), [source archive](paper/swarm-dynamics-source.zip) and [build notes](paper/BUILD.md).{REPORT_NOTE['en']}
- **The 19 October edition:** one long page with eleven chapters and an atlas of {K['cat']} works, in [English]({SITE}en/survey-2026-10-19.html) and [Russian]({SITE}ru/survey-2026-10-19.html) ([frozen files](archive/survey-2026-10-19/README.md)). The text of the survey is as it was; a line at the top leads to the new report, and the links to the report, its PDF and ZIP open the November edition.
- **Chapter texts** in Markdown: [below](#chapters).

## What is counted, and as of when

| Set | Size | As of |
|---|---|---|
| Coded analytic corpus, behind the October charts | {K['corpus']} records | 3 October 2026 |
| Catalogue | {K['all']} records ({K['cat']} on 19 October, {K['nadd']} added on 12 November, {K['nlater']} on 17 November) | 17 November 2026 |
| Sources on the website's map, one per primary link | {K['pts']} | 17 November 2026 |
| Team and population size samples | {K['team_n']} teams, {K['soc_n']} populations | 17 November 2026 |
| December selection, counted apart | {S['n']} sources | {build_field.date_text(D.READ_ON, 'en')} |

[CATALOG.md](CATALOG.md) lists the records by theme, the December selection first ([по-русски](CATALOG.ru.md)); [COVERAGE.md](COVERAGE.md) shows where the survey's cards and the added records sit on the website. Data: the [registry of works](data/works.json) with its [BibTeX](data/bib/works.bib) and [figure provenance](data/figures.json) (3 October); the [19 October supplement](updates/2026-10-19/en.md); the additions of [12 November](updates/2026-11-12/map-catalogue.json) and [17 November](updates/2026-11-17/additions.json) with BibTeX ([12](updates/2026-11-12/references.bib), [17](updates/2026-11-17/references.bib)); the [typed scale sample](data/scale-2026-11.json), the [comparison matrix](paper/evidence-matrix.json) and the [December evidence]({D.FOLDER}/evidence.json).

## How big real swarms are

As of 17 November 2026, the size of a group of interacting agents can be compared in {K['C']} of the catalogue's {K['records']} records. In {K['team_n']} of them a team's joint result was measured: the median is {K['team_med']} agents, {K['at100']} teams have at least 100 agents and {K['at1000']} at least 1,000, {_WORD['en'][_BIG['exact']]} with an exact count and {_WORD['en'][_BIG['approximate']]} with an approximate one. {_WORD['en'][_REPORTS].capitalize()} of those {_WORD['en'][K['at1000']]} are known from reports of labs and companies, without a control run. A curve over team size reaches 1,024 agents in two works, Agensh (equal time, unequal compute) and COMPASS (simulated robot flocks). In {K['soc_n']} records the group is the population of a social experiment, a game or a market; the median lies between {K['soc_lo']} and {K['soc_hi']}, an interval because {_WORD['en'][K['soc_bounds']]} sizes are known only as bounds. These figures describe the catalogue's records. [SCALE.md](SCALE.md) lists each one with the counting rule.

<details>
<summary>The earlier picture: the snapshot of 3 October 2026</summary>

{picture("scale", "en", f"Reported population sizes in {K['known']} of {K['corpus']} coded records as of 3 October 2026, one bar per record on a log scale: the median is {K['med']} agents; " + "; ".join(f"{v} report at least {fnum(t, 'en')}" for t, v in LD['rows']) + ".", README_ASSETS)}

In that snapshot {K['known']} of the {K['corpus']} coded records reported a population size, with a median of {K['med']}. The sizes mixed live runs, simulations with surrogate models and counts for whole platforms, such as the roughly 30,000 agents at work on different tasks across Anthropic's internal platform, so the median described no single kind of group. [Chapter 1](content/en/ch01.md) separates three meanings of “swarm size”: agents working at once, participants over a whole period and platform capacity.

{chart("dash_scale", "en", "Every record of the corpus placed by number of agents (log scale) and evidence class. Filled points: the largest population a record reports for one run or system; open points: a total accumulated over the whole period; diamonds: a stated platform capacity.", README_ASSETS)}

</details>

## One run in numbers: 1,024 agents on pandoc

{picture("agensh-pandoc", "en", "Share of pandoc's hidden tests passed in 6 hours: 33.89% with one agent, 41.75% with 8, 43.11% with 32, 50.94% with 128, 55.06% with 1,024; ticks mark the mean over five tasks for 1–128 agents (19.31, 20.68, 26.52 and 28.78%).")}

In *Agensh: Scaling Organizational Intelligence to 1,024 Agents*, Microsoft Research gave up to 1,024 identical GPT-5.6-sol agents with no appointed leader six hours to rebuild pandoc, which they could study only by running it. The share of hidden tests passed rose from 33.89% with one agent to 55.06% with 1,024. Time was held equal, tokens were not, and the team of 1,024 ran on pandoc only ([Chapter 5](content/en/ch05.md)).

## Chapters

The chapter texts of the survey in Markdown, which GitHub renders, arranged by topic. The website arranges the material by question; the December selection is there and in the catalogue.

<details>
<summary>Eleven chapters</summary>

{chapters("en")}

The [ten findings](content/en/index.md) close the main text, before the open questions. [About](content/en/about.md) describes how the corpus was assembled, and the [glossary](content/en/glossary.md) defines terms used in a narrow sense.

</details>

<details>
<summary>What the 19 October supplement changed</summary>

A targeted search after the 3 October cut-off added five preprints, two engineering reports (Google Research's Deep Review and the UK AI Security Institute's Transect) and a February paper on Moltbook, read in its October revision. Two conclusions changed. ScaleMAS added a second direct comparison of shared and private memory: four identical Qwen3.5-9B agents answer {MEM['shared']}% of BrowseComp-Plus questions with a shared store, {MEM['private']}% with private stores and {MEM['none']}% independently, at equal team size rather than equal compute, while the earlier comparison had found private memory slightly better. And in Multi-Agent Transactive Memory a skewed index did not mean skewed reading: the model that supplied 77.82% of the ALFWorld index accounted for 25.6% of SVMRank retrievals. Details: [`updates/2026-10-19/`](updates/2026-10-19/en.md).

{picture("memory", "en", f"ScaleMAS, BrowseComp-Plus: four identical agents answer {MEM['shared']}% correctly with a shared store, {MEM['private']}% with private stores and {MEM['none']}% without a store; equal team size, not equal compute. The earlier ablation found private memory slightly better, 49.43 vs 48.62.")}

</details>

## Rights

Text, tables and data: CC BY 4.0 ([LICENSE-CONTENT.md](LICENSE-CONTENT.md)). Build code: MIT ([LICENSE](LICENSE)). Figures reproduced from the surveyed works keep their owners' rights and are not covered by these licences; [RIGHTS.md](RIGHTS.md) gives the terms for each one.

## Cite

{bibtex()}

See also [CITATION.cff](CITATION.cff).

## Authors

Anton Razzhigaev set the scope of the survey, made the editorial decisions and is responsible for the publication. Ouroboros, an AI agent system, collected and read the sources, wrote the cards, ran the checks and prepared the text.

## Build

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m playwright install chromium webkit
make site field catalog check    # website and delivery/ (byte-identical on every rebuild); CATALOG, RIGHTS, READMEs, December BibTeX; checks
make figures                     # optional: derivatives of the figures the website shows (needs Pillow)
make qa-field qa-research        # browser checks of the website: Chromium and WebKit, desktop and phone, no JavaScript
make coverage                    # every part of the frozen 19 October text is on its page
make charts                      # optional: the survey's own charts and this README's scale chart
make qa qa-features              # page, figures, diagrams and interactions
```

`scripts/build_field.py` builds the website from `field/field.css`, `field/field.js` and one text file per language (`field/en.json`, `field/ru.json`). Its research sections take cards from `content/`, comparisons from `paper/evidence-matrix.json`, figures from `assets/field/figures/`, and the December material from `scripts/december.py` and `{D.FOLDER}/evidence.json`. `scripts/check_field.py` compares the two languages' text, sources and numbers and checks the sections and the map against the catalogue; `scripts/check_december.py` checks the December sources. The 19 October survey is frozen in [`archive/survey-2026-10-19/`](archive/survey-2026-10-19/README.md); its README says how the pages on the site differ from the frozen ones; [content/FORMAT.md](content/FORMAT.md) describes the chapter format.
"""

RU = f"""# Awesome Agent Swarms

**Читать на сайте: [по-русски]({SITE}ru/) · [English]({SITE}en/)**

**Статья на английском: [{build_field.PAPER_TITLE}]({build_field.PAPER})** · [PDF](paper/swarm-dynamics.pdf)

[Новое в декабре]({SITE}ru/#december) · [Каталог](CATALOG.ru.md) · [README in English](README.md)

## Когда команда агентов сильнее тех же копий, работающих порознь?

Как проверить, помог ли обмен находками? Сначала дайте одиночке тот же план или разрешите ему начать заново, сохранив рабочие файлы. «Динамика роя LLM-агентов» — обзор того, как команды LLM-агентов делят работу, передают друг другу находки и ошибки и приходят к согласию и что дают дополнительные агенты по времени, качеству и токенам. Авторы — Антон Разжигаев и Ouroboros; тексты на русском и английском.

{picture("topologies", "ru", "Шесть агентов как окна контекста, связанные тремя способами: независимо, через координатора и через общий журнал. Находка агента 3 — салатовый блок; агенты 1 и 5 делают ту же работу заново (коралловые блоки), получают копию от координатора или находят запись в журнале.")}

## Новое в декабре 2026 года

{D.ru_count(S['n'], 'источник', 'источника', 'источников')} {span(S['first'], S['last'], 'ru')}: {D.kinds_text(S, 'ru')}. Новых для каталога — {S['new']}{KNOWN['ru']}. Брали случаи, где видно, кто с кем говорил и по чему судили об успехе; в ноябрьские числа ниже эта подборка не входит.

- **Одна программа против шестнадцати попыток.** На пяти программах ProgramBench с самыми низкими средними баллами общие программы самоуправляемых команд GPT-6.2 Sol прошли в среднем 71,4% скрытых тестов. Доля тестов, пройденных хотя бы в одной из 16 одиночных попыток, в среднем равна 63,0%. Для каждой программы авторы выбрали сохранённую сборку, которая по затратам ближе всего подошла к стоимости 16 попыток, не превысив её. Полный запуск команды мог стоить дороже. Большую часть отрыва дал FFmpeg. {links("smat", "december", "ru")}
- **Дайте одиночке план команды.** На AutomationBench команда Gemini 3.8 Flash решила 56,0% задач, настроенный одиночный агент — 47,2%. Тот же порядок работы команды в одном контексте дал 55,5%. {links("workflow", "dec-plan", "ru")}
- **Видеть всех или трёх соседей?** 32 агента улучшали программы для конкурсной задачи AHC014. На 400 тыс. выходных токенов на агента впереди были те, кто видел всех (69,1% против 63,3% от результата победителя), к 800 тыс. — те, кто видел трёх соседей (71,3% против 69,7%). {links("visibility", "dec-fork", "ru")}
- **Редкий факт должен попасть в общий чат.** Gemma 4 E4B на HiddenBench: после обычного обсуждения верных голосов 30,0%, а когда каждый факт, которого не было хотя бы у одного участника, ровно один раз появлялся в чате, — 93,8%. {links("echo", "dec-echo", "ru")}
- **Довести процесс до конца легче, чем решить задачу.** Команда GPT-6.1 Sol прошла всю процедуру SWE-Team-Bench в 78,4% случаев, а проблему решила в 35,2%. {links("swe", "dec-merge", "ru")}
- **Тысяча агентов и один чат-бот.** Hugging Face за девять дней довела команду агентов DeepSeek до тысячи. Около 6% выходных токенов ушло на сообщения на общей доске и 23% на свёртки контекста. В одном из ранних опытов агент-рецензент одобрил правку с известной проблемой в расчёте на встречную услугу. {links("pybot", "dec-merge", "ru")}
- **Во сколько раз быстрее, зависит от финиша.** При 1{NB}800 агент-часах у каждой команды сотня агентов Anthropic набрала половину своего итогового балла примерно вчетверо быстрее десятки, потратив в 2,5 раза больше выходных токенов, а 95% этого балла — примерно вдесятеро быстрее при 1,14× токенов. {links("anthropic", "dec-time", "ru")}

Все {D.ru_count(S['n'], 'источник', 'источника', 'источников')} с указанием, где смотреть: [декабрьский раздел каталога](CATALOG.ru.md#december) · [BibTeX]({D.BIB_PATH}) · [как искали и отбирали]({D.FOLDER}/METHOD.md).

## Сайт по вопросам

По одной странице на каждом языке. Сначала одна находка проходит четыре схемы связи, дальше в каждом разделе один вопрос; декабрьские источники стоят в тех разделах, к которым относятся.

{questions("ru")}

## Другие способы читать

- **Без сети:** [`delivery/Swarm-Field-RU.html`](delivery/Swarm-Field-RU.html) и [`delivery/Swarm-Field-EN.html`](delivery/Swarm-Field-EN.html): вся страница с рисунками в одном файле, открывается без сервера и сети.
- **Технический отчёт:** [страница статьи]({build_field.PAPER}) с аннотацией, обеими редакциями и записями для цитирования; [PDF](paper/swarm-dynamics.pdf) в формате ACL (на английском), датирован {build_field.date_text(REPORT_DAY, "ru")} года; [исходник LaTeX](paper/main.tex), [архив исходников](paper/swarm-dynamics-source.zip), [как собрать](paper/BUILD.md).{REPORT_NOTE['ru']}
- **Редакция 19 октября:** одна длинная страница из одиннадцати глав с атласом {D.ru_count(K['cat'], 'работы', 'работ', 'работ')}: [по-русски]({SITE}ru/survey-2026-10-19.html) и [по-английски]({SITE}en/survey-2026-10-19.html) ([замороженные файлы](archive/survey-2026-10-19/README.md)). Текст обзора прежний; сверху ссылка на новый отчёт, а ссылки на отчёт, PDF и ZIP ведут на ноябрьскую редакцию.
- **Тексты глав** в Markdown: [ниже](#главы).

## Что посчитано и на какую дату

| Набор | Размер | На дату |
|---|---|---|
| Размеченный аналитический корпус, по нему октябрьские графики | {D.ru_count(K['corpus'], 'запись', 'записи', 'записей')} | 3 октября 2026 |
| Каталог | {D.ru_count(K['all'], 'запись', 'записи', 'записей')} ({K['cat']} на 19 октября, {K['nadd']} добавлено 12 ноября, {K['nlater']} — 17 ноября) | 17 ноября 2026 |
| Источники на карте сайта, по одному на первичную ссылку | {K['pts']} | 17 ноября 2026 |
| Выборки размеров | {D.ru_count(K['team_n'], 'команда', 'команды', 'команд')}, {D.ru_count(K['soc_n'], 'популяция', 'популяции', 'популяций')} | 17 ноября 2026 |
| Декабрьская подборка, считается отдельно | {D.ru_count(S['n'], 'источник', 'источника', 'источников')} | {build_field.date_text(D.READ_ON, 'ru')} |

[CATALOG.ru.md](CATALOG.ru.md) — записи по темам, декабрьская подборка первой ([на английском](CATALOG.md)); в [COVERAGE.md](COVERAGE.md) — где на сайте стоят карточки обзора и добавленные записи. Данные: [реестр работ](data/works.json) с [BibTeX](data/bib/works.bib) и [происхождением рисунков](data/figures.json) (3 октября); [дополнение 19 октября](updates/2026-10-19/ru.md); добавления [12 ноября](updates/2026-11-12/map-catalogue.json) и [17 ноября](updates/2026-11-17/additions.json) с BibTeX ([12](updates/2026-11-12/references.bib), [17](updates/2026-11-17/references.bib)); [типизированная выборка масштаба](data/scale-2026-11.json), [матрица сравнений](paper/evidence-matrix.json) и [декабрьские свидетельства]({D.FOLDER}/evidence.json).

## Сколько агентов в настоящем рое

На 17 ноября 2026 года размер группы взаимодействующих агентов можно сравнить в {K['C']} из {K['records']} записей каталога. В {K['team_n']} из них измерен общий результат команды: медиана — {K['team_med']} агентов, команд от ста агентов — {K['at100']}, от тысячи — {K['at1000']}, у {_WORD['ru_gen'][_BIG['exact']]} из них число точное, у {_WORD['ru_gen'][_BIG['approximate']]} приблизительное. {_WORD['ru_nom'][_REPORTS]} из этих {_WORD['ru_gen'][K['at1000']]} известны по отчётам лабораторий и компаний без контрольного запуска. Кривая по размеру команды доходит до 1{NB}024 агентов в двух работах: Agensh (при равном времени, но не равных вычислениях) и COMPASS (стаи симулированных роботов). В {K['soc_n']} записях группа — это популяция социального опыта, игры или рынка; медиана лежит между {str(K['soc_lo']).replace('.', ',')} и {K['soc_hi']}: у {_WORD['ru_gen'][K['soc_bounds']]} размеров известна только граница. Это числа о записях каталога. Поимённый список с правилом счёта — в [SCALE.md](SCALE.md).

<details>
<summary>Прежняя картина: снимок 3 октября 2026 года</summary>

{picture("scale", "ru", f"Указанные в источниках размеры популяций в {K['known']} из {K['corpus']} записей корпуса на 3 октября 2026 года, по столбцу на запись, логарифмическая шкала: медиана — {K['med']} агентов; " + "; ".join(f"не меньше {fnum(t, 'ru')} агентов — в {v}" for t, v in LD['rows']) + ".", README_ASSETS)}

В этом снимке размер популяции был указан в {K['known']} из {K['corpus']} записей корпуса, медиана — {K['med']}. В одном ряду стояли живые прогоны, симуляции на суррогатных моделях и счётчики целых платформ (например, около 30{NB}000 агентов, занятых разными задачами на внутренней платформе Anthropic), поэтому медиана не описывала ни один вид группы. В [главе 1](content/ru/ch01.md) разведены три смысла «размера роя»: агенты, работающие одновременно, участники за весь период и ёмкость платформы.

{chart("dash_scale", "ru", "Каждая запись корпуса по числу агентов (логарифмическая шкала) и классу доказательств. Закрашенные точки — наибольшая популяция, указанная для одного прогона или системы; пустые — итог, накопленный за весь период; ромбы — заявленная ёмкость платформы.", README_ASSETS)}

</details>

## Один запуск в числах: 1{NB}024 агента на pandoc

{picture("agensh-pandoc", "ru", "Доля пройденных скрытых тестов pandoc за 6 часов: 33,89 % у одного агента, 41,75 % у 8, 43,11 % у 32, 50,94 % у 128, 55,06 % у 1 024; черты — среднее по пяти задачам для 1–128 агентов (19,31, 20,68, 26,52 и 28,78 %).")}

В работе *Agensh: Scaling Organizational Intelligence to 1,024 Agents* исследователи Microsoft Research дали до 1{NB}024 одинаковых агентов GPT-5.6-sol без назначенного руководителя шесть часов на то, чтобы воссоздать pandoc, изучая готовую программу только по её запускам. Доля пройденных скрытых тестов выросла с 33,89{NB}% у одного агента до 55,06{NB}% у 1{NB}024. Уравнено было время, а не токены; команду из 1{NB}024 агентов проверяли только на pandoc ([глава 5](content/ru/ch05.md)).

## Главы

Тексты глав обзора в Markdown, по темам; GitHub показывает их как страницы. На сайте материал собран по вопросам, а декабрьская подборка есть там и в каталоге.

<details>
<summary>Одиннадцать глав</summary>

{chapters("ru")}

[Десять выводов](content/ru/index.md) стоят в конце основного текста, перед открытыми вопросами. В разделе [«Об обзоре»](content/ru/about.md) описано, как собран корпус, а в [словарике](content/ru/glossary.md) — термины, которые обзор использует в узком смысле.

</details>

<details>
<summary>Что изменило дополнение 19 октября</summary>

Целевой поиск после среза 3 октября добавил пять препринтов, два инженерных отчёта (Deep Review от Google Research и Transect от UK AI Security Institute) и февральскую работу о Moltbook в октябрьской версии. Изменились два вывода. ScaleMAS дал второе прямое сравнение общей и личной памяти: четыре одинаковых агента Qwen3.5-9B отвечают верно на {fnum_d(MEM['shared'])}% вопросов BrowseComp-Plus с общим хранилищем, на {fnum_d(MEM['private'])}% с личными и на {fnum_d(MEM['none'])}% без хранилища — при равном числе агентов, а не равных вычислениях, тогда как в прежнем сравнении личная память была чуть лучше. А в Multi-Agent Transactive Memory перекошенный индекс не означал перекошенного чтения: модель, давшая 77,82% индекса ALFWorld, получила 25,6% извлечений SVMRank. Подробности: [`updates/2026-10-19/`](updates/2026-10-19/ru.md).

{picture("memory", "ru", f"ScaleMAS, BrowseComp-Plus: четыре одинаковых агента отвечают верно на {fnum_d(MEM['shared'])}% вопросов с общим хранилищем, на {fnum_d(MEM['private'])}% с личными и на {fnum_d(MEM['none'])}% без хранилища; равное число агентов, а не равные вычисления. Прежняя абляция дала обратное: личная память чуть лучше, 49,43 против 48,62.")}

</details>

## Права

Текст, таблицы и данные — CC BY 4.0 ([LICENSE-CONTENT.md](LICENSE-CONTENT.md)), код сборки — MIT ([LICENSE](LICENSE)). Рисунки, воспроизведённые из работ, остаются под правами владельцев и этими лицензиями не покрываются; условия по каждому — в [RIGHTS.md](RIGHTS.md).

## Как цитировать

{bibtex()}

См. также [CITATION.cff](CITATION.cff).

## Авторы

Антон Разжигаев задал рамку обзора, принимал редакционные решения и отвечает за публикацию. Ouroboros — система ИИ-агентов — собрала и прочитала источники, написала карточки, провела проверки и подготовила текст.

## Сборка

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m playwright install chromium webkit
make site field catalog check    # сайт и delivery/ (при пересборке байт в байт те же); CATALOG, RIGHTS, README, декабрьский BibTeX; проверки
make figures                     # по желанию: производные рисунков сайта (нужен Pillow)
make qa-field qa-research        # браузерные проверки сайта: Chromium и WebKit, компьютер и телефон, без JavaScript
make coverage                    # весь замороженный текст от 19 октября есть на его странице
make charts                      # по желанию: собственные графики обзора и график масштаба этого README
make qa qa-features              # страница, рисунки, схемы и интерактив
```

Сайт собирает `scripts/build_field.py` из `field/field.css`, `field/field.js` и одного текстового файла на язык (`field/ru.json`, `field/en.json`). Исследовательские разделы берут карточки из `content/`, сравнения из `paper/evidence-matrix.json`, рисунки из `assets/field/figures/`, декабрьский материал из `scripts/december.py` и `{D.FOLDER}/evidence.json`. `scripts/check_field.py` сравнивает текст, источники и числа двух языков и сверяет разделы и карту с каталогом, `scripts/check_december.py` проверяет декабрьские источники. Обзор от 19 октября заморожен в [`archive/survey-2026-10-19/`](archive/survey-2026-10-19/README.md); чем страницы на сайте отличаются от замороженных, сказано в README этой папки; формат глав описан в [content/FORMAT.md](content/FORMAT.md).
"""


def check(name, text):
    """No unfilled placeholder, every local file is there, every link into the site lands on an element of its page."""
    assert "{" not in re.sub(r"```bibtex.*?```", "", text, flags=re.S), f"unfilled placeholder in {name}"
    for path in re.findall(r'(?:src|srcset)="([^"]+)"|\]\(((?!https?:)[^)#]+)', text):
        p = path[0] or path[1]
        assert os.path.exists(os.path.join(ROOT, p)), f"{name}: missing {p}"
    for lang in ("en", "ru"):
        anchors = set(re.findall(re.escape(f"({SITE}{lang}/#") + r"([\w-]+)\)", text))
        if anchors:
            page = build_field.page(lang, site=True)
            lost = sorted(a for a in anchors if f'id="{a}"' not in page)
            assert not lost, f"{name}: the {lang} page has no {lost}"


if __name__ == "__main__":
    site_story.write_illustrations()
    write_scale_posters()
    for name, text in (("README.md", EN), ("README.ru.md", RU)):
        check(name, text)
        open(os.path.join(ROOT, name), "w", encoding="utf-8").write(text)
    print("README.md", len(EN), "README.ru.md", len(RU))
