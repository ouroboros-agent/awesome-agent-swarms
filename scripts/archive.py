#!/usr/bin/env python3
"""The frozen detailed survey of 19 October 2026: archive/survey-2026-10-19/.

  python scripts/archive.py                    # verify the store, the pinned originals and (if built) the copies in site/
  python scripts/archive.py --reproduce DIR    # also render the pages again from the frozen content into DIR and compare

archive/survey-2026-10-19/site/ holds the pages as published (one page per language, the former page addresses that
forward to it) and every file they load or offer: style, scripts, the figures and charts with their web sizes, the
dated data files. archive/survey-2026-10-19/content/ holds the Markdown those pages were rendered from.
manifest.json lists every file with its size and SHA-256. Nothing here is rewritten by a generator: scripts/build_site.py
installs these bytes into site/ (install) and renders nothing of the dated survey from the current content/.

What the checks say:
  store      every file of the manifest is in the store with the same bytes, and the store has no other file;
  originals  the 46 figure files of assets/figures/ still have the bytes the survey shows (new derivatives get new paths);
  site       when site/ is built, each archived file there equals the store;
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
        _compare(m["site"], site_dir, "installed", errs)
    return errs


def install(site_dir):
    """Copy the frozen pages and their files into site_dir, each checked against the manifest. Returns the paths."""
    errs = verify()
    if errs:
        raise SystemExit("archive: the store does not match its manifest:\n  " + "\n  ".join(errs[:20]))
    out = []
    for r in manifest()["site"]:
        dst = os.path.join(site_dir, r["path"])
        os.makedirs(os.path.dirname(dst), exist_ok=True)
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
