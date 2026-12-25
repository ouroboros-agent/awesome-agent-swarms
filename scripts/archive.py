#!/usr/bin/env python3
"""The frozen detailed survey of 19 October 2026: archive/survey-2026-10-19/.

  python scripts/archive.py                    # verify the store, the pinned originals and (if built) the copies in site/
  python scripts/archive.py --reproduce DIR    # also render the pages again from the frozen content into DIR and compare

archive/survey-2026-10-19/site/ holds the pages as published (one page per language, the former page addresses that
forward to it) and every file they load or offer: style, scripts, the figures and charts with their web sizes, the
dated data files. archive/survey-2026-10-19/content/ holds the Markdown those pages were rendered from.
manifest.json lists every file with its size and SHA-256. Nothing here is rewritten by a generator: scripts/build_site.py
installs these bytes into site/ (install) and renders nothing of the dated survey from the current content/.

The two survey pages in site/ differ from the store by the replacements of EDITS and by nothing else: their own title and
full addresses in the head, a line at the top that leads to the new report, and links to the record, the PDF and the ZIP
of November, the edition their "How to cite" names. The store keeps the pages as they were.

What the checks say:
  store      every file of the manifest is in the store with the same bytes, and the store has no other file;
  originals  the 46 figure files of assets/figures/ still have the bytes the survey shows (new derivatives get new paths);
  site       when site/ is built, each archived file there equals the store, the two survey pages with EDITS applied;
  reproduce  (on request) the current renderer, fed the frozen content, gives the frozen HTML again. This one also
             depends on the renderer's code and data inputs staying as they were; the manifest pins those inputs
             (renderer_inputs) so that a difference can be traced. The archive itself does not depend on it.
"""
import hashlib
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "survey-2026-10-19"
DIR = os.path.join(ROOT, "archive", NAME)
SITE = os.path.join(DIR, "site")            # the frozen output
CONTENT = os.path.join(DIR, "content")      # the frozen input of its pages

WEB = "https://awesome-agent-swarms.ai/"
NOVEMBER = "https://github.com/ouroboros-agent/awesome-agent-swarms/{}/9e1e8f9d24b6f2b412e1362629a24492e2bcdf9b/paper/"


def _edits(lang, old_title, title, lead, day):
    """What site/<lang>/survey-2026-10-19.html changes in the stored page: (text there, its replacement, how many times)."""
    other = "ru" if lang == "en" else "en"
    return (
        (f"<title>{old_title}</title>", f"<title>{title}</title>", 1),
        (f'<link rel="alternate" hreflang="{other}" href="../{other}/{NAME}.html"><link rel="alternate" hreflang="{lang}" href="{NAME}.html">',
         f'<link rel="canonical" href="{WEB}{lang}/{NAME}.html"><link rel="alternate" hreflang="{other}" href="{WEB}{other}/{NAME}.html">'
         f'<link rel="alternate" hreflang="{lang}" href="{WEB}{lang}/{NAME}.html"><link rel="alternate" hreflang="x-default" href="{WEB}en/{NAME}.html">', 1),
        ('<header class="topbar">',      # the style sheet is frozen too, so the line carries its own style
         '<p style="margin:0;padding:12px var(--gut);background:var(--bg-2);color:var(--ink-2);font-size:15px;line-height:1.45;text-align:center;text-wrap:balance">'
         f'{lead}: <a href="{WEB}paper/" hreflang="en" lang="en" style="text-decoration:underline;text-underline-offset:3px">'
         f'On the Dynamics of LLM Agent Swarms: Scaling, Coordination, and Collective Behavior</a>, {day}</p>\n<header class="topbar">', 1),
        ('href="../paper/index.html"', f'href="{WEB}paper/#november-2026"', 4),
        ('href="../paper/swarm-dynamics.pdf"', f'href="{NOVEMBER.format("blob")}swarm-dynamics.pdf"', 3),
        ('href="../paper/swarm-dynamics-source.zip"', f'href="{NOVEMBER.format("raw")}swarm-dynamics-source.zip"', 3),
    )


EDITS = {
    f"en/{NAME}.html": _edits("en", "On the Dynamics of LLM Agent Swarms: Scaling, Coordination, and Collective Behavior",
                              "Survey of 19 October 2026 · On the Dynamics of LLM Agent Swarms",
                              "New edition of the technical report", "22 December 2026"),
    f"ru/{NAME}.html": _edits("ru", "Динамика роёв LLM-агентов: Масштабирование, координация и коллективное поведение",
                              "Обзор от 19 октября 2026 · Динамика роёв LLM-агентов",
                              "Новая редакция технического отчёта, на английском", "22 декабря 2026"),
}


def manifest():
    with open(os.path.join(DIR, "manifest.json"), encoding="utf-8") as f:
        return json.load(f)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _tree(base):
    return sorted(os.path.relpath(os.path.join(dp, f), base).replace(os.sep, "/") for dp, _, fs in os.walk(base) for f in fs)


def _compare(rows, base, label, errs):
    for r in rows:
        p = os.path.join(base, r["path"])
        if not os.path.isfile(p):
            errs.append(f"{label}: missing {r['path']}")
        elif os.path.getsize(p) != r["bytes"] or sha(p) != r["sha256"]:
            errs.append(f"{label}: changed {r['path']}")


def published(path):
    """The bytes of an archived page in site/: the store's, with the EDITS of that page. A replacement that does not find
    exactly the places it names stops the build."""
    with open(os.path.join(SITE, path), encoding="utf-8", newline="") as f:
        t = f.read()
    for old, new, times in EDITS[path]:
        if t.count(old) != times:
            raise SystemExit(f"archive: {path}: {t.count(old)} places instead of {times} for {old[:90]}")
        t = t.replace(old, new)
    return t.encode("utf-8")


def verify(site_dir=None):
    """Errors of the store, of the pinned originals and, when site_dir is given, of the installed copies."""
    m, errs = manifest(), []
    _compare(m["site"], SITE, "store site", errs)
    _compare(m["content"], CONTENT, "store content", errs)
    for base, rows, label in ((SITE, m["site"], "store site"), (CONTENT, m["content"], "store content")):
        extra = sorted(set(_tree(base)) - {r["path"] for r in rows})
        errs += [f"{label}: file outside the manifest {p}" for p in extra]
    _compare(m["originals"], ROOT, "original figure", errs)
    if site_dir:
        _compare([r for r in m["site"] if r["path"] not in EDITS], site_dir, "installed", errs)
        for path in EDITS:
            p = os.path.join(site_dir, path)
            if not os.path.isfile(p):
                errs.append(f"installed: missing {path}")
            elif os.path.isfile(os.path.join(SITE, path)) and open(p, "rb").read() != published(path):
                errs.append(f"installed: {path} is not the stored page with EDITS")
    return errs


def install(site_dir):
    """Copy the frozen pages and their files into site_dir, each checked against the manifest, and apply EDITS to the two
    survey pages. Returns the paths."""
    errs = verify()
    if errs:
        raise SystemExit("archive: the store does not match its manifest:\n  " + "\n  ".join(errs[:20]))
    out = []
    for r in manifest()["site"]:
        dst = os.path.join(site_dir, r["path"])
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if r["path"] in EDITS:
            with open(dst, "wb") as f:
                f.write(published(r["path"]))
        else:
            shutil.copyfile(os.path.join(SITE, r["path"]), dst)
        out.append(r["path"])
    return out


def changed_inputs():
    """Renderer inputs whose bytes differ from the ones the frozen pages were built with."""
    out = []
    for r in manifest()["renderer_inputs"]:
        p = os.path.join(ROOT, r["path"])
        if not os.path.isfile(p) or sha(p) != r["sha256"]:
            out.append(r["path"])
    return out


def reproduce(out_dir):
    """Render the dated survey again from the frozen content into out_dir; list the pages that differ from the store."""
    import build_site
    built = build_site.render_dated_survey(out_dir)
    return [p for p in built if not os.path.isfile(os.path.join(SITE, p)) or sha(os.path.join(SITE, p)) != sha(os.path.join(out_dir, p))], built


if __name__ == "__main__":
    site = os.path.join(ROOT, "site")
    built_here = os.path.isfile(os.path.join(site, "ru", NAME + ".html"))
    errs = verify(site if built_here else None)
    m = manifest()
    print(f"archive {NAME}: {len(m['site'])} files of the pages, {len(m['content'])} of their content, {len(m['originals'])} original figures"
          + (", copies in site/ checked" if built_here else ", site/ not built"))
    if "--reproduce" in sys.argv:
        out = sys.argv[sys.argv.index("--reproduce") + 1]
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        diff, built = reproduce(out)
        drift = changed_inputs()
        print(f"reproduce: {len(built) - len(diff)} of {len(built)} pages rendered from the frozen content equal the store"
              + (f"; renderer inputs changed since the freeze: {', '.join(drift)}" if drift else "; renderer inputs unchanged"))
        errs += [f"reproduce: differs {p}" for p in diff]
    for e in errs[:60]:
        print("FAIL", e)
    print("archive errors:", len(errs))
    sys.exit(1 if errs else 0)
