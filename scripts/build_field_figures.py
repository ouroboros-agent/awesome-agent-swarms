#!/usr/bin/env python3
"""Derivatives of the figures the Field page shows: assets/field/figures/<name>.webp, listed in data/field-figures.json.

  python scripts/build_field_figures.py           # make the derivatives that are missing or out of date, rewrite the list
  python scripts/build_field_figures.py --check   # every figure the page uses has its derivative, made from today's original

The originals in assets/figures/ are never changed; the survey of 19 October 2026 keeps showing them from its archive.
The six charts of the survey itself (assets/charts/dash_*_<lang>_dark.png, the 3 October snapshot) get derivatives too,
one per language, for the dated history part of the scale block.
A derivative is the original on a white ground where it has transparency, at most 2000 px wide, saved as WebP: lossy
at quality 86, or lossless when that file is the smaller one. Small labels of the checked figures stay sharp at that
quality; a figure that needs more gets its own entry in QUALITY. The derivatives are committed, so the page build
(scripts/build_field.py) embeds and copies the same bytes everywhere and does not need Pillow; this script does.
"""
import hashlib
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import field_research as R

SRC = os.path.join(ROOT, "assets", "figures")
OUT_DIR = "assets/field/figures"
LIST = os.path.join(ROOT, "data", "field-figures.json")
MAX_W = 2000
QUALITY = {}          # file -> lossy quality, where 86 is not enough
# The author placed the next panel letter in the left margin of this panel.
PANEL_A = {"anthropic-art-enzymes_fig1.png": [60, 0, 2112, 330]}
RULE = ("the original on white where transparent, at most 2000 px wide, WebP: lossy at quality 86 (method 6), "
        "or lossless when that is smaller; an explicitly credited panel is cropped before resizing")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def src_path(file):
    """Where the original of a figure is: the survey's own charts in assets/charts/, everything else in assets/figures/."""
    return os.path.join(ROOT, "assets", "charts" if file.startswith("dash_") else "figures", file)


def make(file):
    from PIL import Image
    src = open(src_path(file), "rb").read()
    im = Image.open(io.BytesIO(src))
    sw, sh = im.size
    crop = PANEL_A.get(file)
    if crop:
        assert sw == crop[2] and sh > crop[3], (file, im.size, crop)
        im = im.crop(tuple(crop))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        ground = Image.new("RGB", im.size, (255, 255, 255))
        ground.paste(im, mask=im.getchannel("A"))
        im = ground
    else:
        im = im.convert("RGB")
    if im.width > MAX_W:
        im = im.resize((MAX_W, round(im.height * MAX_W / im.width)), Image.LANCZOS)
    q = QUALITY.get(file, 86)
    lossy, lossless = io.BytesIO(), io.BytesIO()
    im.save(lossy, "WEBP", quality=q, method=6)
    im.save(lossless, "WEBP", lossless=True, method=6)
    mode, data = (f"lossy-q{q}", lossy.getvalue()) if len(lossy.getvalue()) < len(lossless.getvalue()) else ("lossless", lossless.getvalue())
    tag = "-panel-a" if crop else ""
    rel = f"{OUT_DIR}/{os.path.splitext(file)[0]}{tag}.webp"
    return dict(file=rel, w=im.width, h=im.height, bytes=len(data), sha256=sha(data), mode=mode,
                src=os.path.relpath(src_path(file), ROOT), src_w=sw, src_h=sh, src_sha256=sha(src), **({"crop":crop} if crop else {})), data


def current():
    return json.load(open(LIST, encoding="utf-8")) if os.path.exists(LIST) else {"figures": {}}


def problems():
    """What is wrong with the committed derivatives, for the figures the page uses."""
    have, errs = current()["figures"], []
    for file in R.used_figures():
        d = have.get(file)
        if not d:
            errs.append(f"{file}: no derivative listed")
            continue
        p = os.path.join(ROOT, d["file"])
        if not os.path.isfile(p):
            errs.append(f"{file}: {d['file']} is missing")
        elif sha(open(p, "rb").read()) != d["sha256"]:
            errs.append(f"{file}: {d['file']} differs from the list")
        if sha(open(src_path(file), "rb").read()) != d["src_sha256"]:
            errs.append(f"{file}: the original changed after its derivative was made")
        if d.get("crop") != PANEL_A.get(file):
            errs.append(f"{file}: the displayed panel changed")
    return errs


if __name__ == "__main__":
    if "--check" in sys.argv:
        e = problems()
        for x in e:
            print("FAIL", x)
        print(f"figure derivatives: {len(R.used_figures())} used, {len(e)} problems")
        sys.exit(1 if e else 0)
    have = current()["figures"]
    out, made = {}, 0
    os.makedirs(os.path.join(ROOT, OUT_DIR), exist_ok=True)
    for file in R.used_figures():
        d = have.get(file)
        src_sha = sha(open(src_path(file), "rb").read())
        if d and d.get("crop") == PANEL_A.get(file) and d["src_sha256"] == src_sha and os.path.isfile(os.path.join(ROOT, d["file"])) and sha(open(os.path.join(ROOT, d["file"]), "rb").read()) == d["sha256"]:
            out[file] = d        # an existing derivative is kept byte for byte: another Pillow would encode it differently
            continue
        d, data = make(file)
        with open(os.path.join(ROOT, d["file"]), "wb") as f:
            f.write(data)
        out[file] = d
        made += 1
    json.dump({"rule": RULE, "figures": out}, open(LIST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(LIST, "a").write("\n")
    total = sum(d["bytes"] for d in out.values())
    print(f"{len(out)} derivatives ({made} made now), {total} bytes; originals {sum(os.path.getsize(src_path(f)) for f in out)} bytes")
