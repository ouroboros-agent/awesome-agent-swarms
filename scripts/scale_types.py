#!/usr/bin/env python3
"""What the number of agents means in every record of the catalogue: data/scale-2026-11.json.

  python scripts/scale_types.py              # check the file against the catalogue and print the statistics the pages quote
  python scripts/scale_types.py --write      # also write SCALE.md and data/scale-2026-11-summary.json
  python scripts/scale_types.py --scenarios OUT.json   # write every enumerated scenario with its denominators

The file holds one row for each of the catalogue's records. A row says what was found (its outcome), what kind of number
it is, the number with its qualifier, the configuration the number belongs to, and the basis of the reading. The rule of
counting is in the file ("rule"): N is the largest configuration of interacting LLM contexts that an executed experiment
confirms. This is a screening of the whole catalogue, not a full reading of every primary source; the basis of each row
says how far the reading went.

Two samples are drawn on the scale scene of the Field page: "team" (a joint task with a measured result) and "society"
(the behaviour of the group itself was measured). A number can be exact, approximate, a peak or a bound. A bound has a
lower end and sometimes a known upper end, so a median is computed twice: with every bound at its lower end and with
every bound at its upper end, an unknown upper end standing above all other values (a rank, never a size). The two
results are the ends of an interval for a fixed composition of the sample; it is not a confidence interval.

The snapshot of 3 October 2026 (153 records, 99 values filed as simultaneous, median 7; 42 / 15 / 7 / 4 at the
thresholds) is unchanged in data/works.json and stays asserted as history in scripts/build_field.py, scripts/scenes.py
and scripts/site_story.py. Where a row's number differs from that registry's value, the file names the reason
("registry_differences"); the check below fails on a difference without one.
"""
import itertools
import json
import math
import os
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import catalogue

FILE = os.path.join(ROOT, "data", "scale-2026-11.json")
OUT_MD = os.path.join(ROOT, "SCALE.md")
OUT_SUMMARY = os.path.join(ROOT, "data", "scale-2026-11-summary.json")
THRESHOLDS = (10, 100, 1000)
DRAWN = ("team", "society")          # the two samples of interacting groups shown as dots
ORDER = ("team", "society", "surrogate", "solo", "parallel", "nodes", "cumulative", "platform", "cap", "unsized")
OUTCOMES = ("C", "O", "X", "U", "E")
BOUNDS = (">", ">=")
_DOC = []


def doc():
    if not _DOC:
        _DOC.append(json.load(open(FILE, encoding="utf-8")))
    return _DOC[0]


def rows(kind=None, outcome=None):
    return [r for r in doc()["rows"] if (kind is None or r["type"] == kind) and (outcome is None or r["outcome"] == outcome)]


def sample(kind):
    """The records of one drawn sample: outcome C, the given kind."""
    return rows(kind, "C")


def lower(r):
    """The lower end of a row's number: the number itself, or the next integer for 'more than n'."""
    return r["n"] + 1 if r["q"] == ">" else r["n"]


def upper(r):
    """The upper end: the number itself; a stated finite bound; or infinity as a rank for a bound whose upper end is unknown."""
    if r["q"] in BOUNDS:
        return r["upper"] if r.get("upper") is not None else math.inf
    return r["n"]


def values(kind):
    """Lower ends of a sample, sorted (what the dots of the scale scene show)."""
    return sorted(lower(r) for r in sample(kind))


def _num(x):
    return int(x) if float(x) == int(x) else x


def _median(vals):
    return _num(statistics.median(sorted(vals)))


def _precision(r):
    return "bound" if r["q"] in BOUNDS else "approximate" if r["q"] == "~" else "peak" if r["q"] == "pk" else "exact"


def stats():
    """Counts per outcome and kind; for the two drawn samples the median as an interval of the censored values, the counts
    at the thresholds with their qualifiers, and the records whose number is a bound."""
    d = doc()
    out = {"as_of": d["as_of"], "catalogue": len(catalogue.current()), "records": len(d["rows"]),
           "outcomes": {o: len(rows(outcome=o)) for o in OUTCOMES},
           "other": {t: len(rows(t, "O")) for t in ORDER if t not in DRAWN}}
    for t in DRAWN:
        rs = sample(t)
        lo, hi = [lower(r) for r in rs], [upper(r) for r in rs]
        at = {}
        for k in THRESHOLDS:
            sure = [r for r in rs if lower(r) >= k]
            at[k] = {"sure": len(sure), "possible": sum(1 for r in rs if upper(r) >= k),
                     "exact": sum(1 for r in sure if _precision(r) in ("exact", "peak")),
                     "approximate": sum(1 for r in sure if _precision(r) == "approximate"),
                     "bound": sum(1 for r in sure if _precision(r) == "bound")}
        out[t] = {"n": len(rs), "median": [_median(lo), _median(hi)], "at": at, "max": max(lo),
                  "precision": {p: sum(1 for r in rs if _precision(r) == p) for p in ("exact", "approximate", "peak", "bound")},
                  "bounds": sorted(r["id"] for r in rs if r["q"] in BOUNDS),
                  "about_10000": sorted(r["id"] for r in rs if r["q"] == "~" and r["n"] >= 10000)}
    return out


def median_text(m, sep="–", dec="."):
    """'8' for a point, '8–8.5' for an interval."""
    f = lambda x: str(x).replace(".", dec)
    return f(m[0]) if m[0] == m[1] else f(m[0]) + sep + f(m[1])


# ---------------------------------------------------------------- scenarios
def _base(upper_rank):
    return {r["id"]: (r["type"], upper(r) if upper_rank else lower(r)) for r in rows(outcome="C")}


def scenario(active, upper_rank):
    """Team and society medians and denominators with the named switches on, bounds at their lower or their upper end."""
    sw, by = doc()["scenarios"]["switches"], {r["id"]: r for r in doc()["rows"]}
    v = _base(upper_rank)
    for name in active:
        s = sw[name]
        for i in s.get("drop", []):
            v.pop(i)
        for i, t in s.get("retype", {}).items():
            v[i] = (t, v[i][1])
        for i, (t, n) in s.get("add", {}).items():
            v[i] = (t, n)
        for i, n in s.get("set", {}).items():
            bound = by[i]["q"] in BOUNDS and by[i].get("upper") is None
            v[i] = (v[i][0], math.inf if upper_rank and bound else n)
    res = {"switches": list(active), "bounds_at": "upper" if upper_rank else "lower"}
    for t in DRAWN:
        ns = [n for k, n in v.values() if k == t]
        res[t] = {"records": len(ns), "median": _median(ns)}
    return res


def scenarios():
    names = list(doc()["scenarios"]["switches"])
    out = []
    for bits in itertools.product((0, 1), repeat=len(names)):
        act = [n for n, b in zip(names, bits) if b]
        for ur in (False, True):
            out.append(scenario(act, ur))
    return out


def _span(sel):
    return {t: {"median_range": [min(x[t]["median"] for x in sel), max(x[t]["median"] for x in sel)],
                "record_count_range": [min(x[t]["records"] for x in sel), max(x[t]["records"] for x in sel)]} for t in DRAWN}


def summary():
    """The derived numbers in one object: the statistics of the samples, the baseline at both ends of the bounds, and the
    ranges of the enumerated scenarios layer by layer, each with its number of scenarios and its denominators."""
    d, s, sc = doc(), stats(), scenarios()
    lay = {}
    for name, sws in d["scenarios"]["layers"].items():
        sel = [x for x in sc if set(x["switches"]) <= set(sws)]
        lay[name] = dict(switches=sws, scenarios=len(sel), **_span(sel))
    return {"as_of": d["as_of"],
            "scope": "Arithmetic of the screening of the catalogue's 337 records and of explicitly chosen scenarios; not 337 primary sources read in full, not an estimate for the field, and no range here is a confidence interval.",
            "records": s["records"], "outcomes": s["outcomes"], "other_kinds": s["other"],
            "team": s["team"], "society": s["society"],
            "baseline": {"bounds_at_lower_end": scenario([], False), "bounds_at_upper_end": scenario([], True)},
            "layers": lay,
            "all_switches": dict(switches=len(d["scenarios"]["switches"]), scenarios=len(sc), **_span(sc)),
            "corrections_after_screening_package": [c["id"] for c in d["screening"]["corrections_after"]],
            "corrections_after_milestone_3": [c["id"] for c in d["screening"]["closing_corrections"]["rows"]]}


# ---------------------------------------------------------------- checks
def problems():
    d, errs = doc(), []
    cur = {w["id"]: w for w in catalogue.current()}
    ids = [r["id"] for r in d["rows"]]
    if len(ids) != len(set(ids)):
        errs.append("a record has two rows")
    if set(ids) != set(cur):
        errs.append(f"rows and catalogue differ: missing {sorted(set(cur) - set(ids))[:5]}, extra {sorted(set(ids) - set(cur))[:5]}")
    for r in d["rows"]:
        i, o, t, n, q = r["id"], r["outcome"], r["type"], r["n"], r["q"]
        if o not in d["outcomes"] or t not in d["types"]:
            errs.append(f"{i}: unknown outcome or kind")
            continue
        if q is not None and q not in d["qualifiers"]:
            errs.append(f"{i}: unknown qualifier {q}")
        if not r.get("config") or not r.get("basis") or any(b not in d["basis"] for b in r["basis"]):
            errs.append(f"{i}: needs its configuration and a known basis")
        if (n is None) != (q is None) and q != "rng":
            errs.append(f"{i}: a number and its qualifier go together")
        if o == "C":
            if t not in DRAWN or not isinstance(n, int) or n < 2 or q not in ("=", "~", ">", ">=", "pk"):
                errs.append(f"{i}: a comparable configuration needs the kind team or society and a whole number with a qualifier")
            if r.get("upper") is not None and (q not in BOUNDS or r["upper"] <= lower(r)):
                errs.append(f"{i}: an upper end belongs to a bound and lies above its lower end")
        else:
            if r.get("upper") is not None:
                errs.append(f"{i}: only a comparable configuration carries an upper end")
            if o == "E" and t != "excluded" or o != "E" and t == "excluded":
                errs.append(f"{i}: the kind 'excluded' and the outcome E go together")
            if o == "O" and t in DRAWN:
                errs.append(f"{i}: outcome O needs a kind other than team or society")
            if o == "X" and (n is not None or t != "unsized"):
                errs.append(f"{i}: outcome X states no number")
    # the registry of 3 October: a number that differs from its value needs a stated reason, and only such rows have one
    dif = {}
    for w in catalogue.BASE["works"]:
        c = w.get("corpus") or {}
        if c and c.get("scale_kind") != "none":
            want = c.get("agents_max_simultaneous") if c["scale_kind"] == "simultaneous" else (c.get("agents_total") if c.get("agents_total") is not None else c.get("agents_max_simultaneous"))
            r = next((x for x in d["rows"] if x["id"] == w["id"]), None)
            if r and r["n"] != want:
                dif[w["id"]] = (want, r["n"])
    named = d["registry_differences"]
    for i, (want, n) in dif.items():
        if not named.get(i):
            errs.append(f"{i}: its number {n} differs from the registry's {want} and no reason is given in registry_differences")
    for i in named:
        if i not in dif:
            errs.append(f"{i}: named in registry_differences but its number equals the registry's")
    for m in d["landmarks"]:
        r = next((x for x in d["rows"] if x["id"] == m["record"]), None)
        if not r or r["n"] != m["n"] or r["outcome"] == "C":
            errs.append(f"landmark {m['record']}: must be a row outside the drawn samples, with the same number")
    # the texts speak of the teams of a thousand or more by count and by qualifier: the list must be exactly those rows
    lt = d["large_teams"]
    big = {r["id"]: _precision(r) for r in sample("team") if lower(r) >= lt["at_least"]}
    if sorted(big) != sorted(lt["records"]) or sorted(lt["exact"]) != sorted(i for i, p in big.items() if p == "exact") \
            or sorted(lt["approximate"]) != sorted(i for i, p in big.items() if p == "approximate"):
        errs.append(f"large_teams does not match the sample ({big}): read the sentence about them in the scale block, the README and the report again")
    # the scenarios name rows that exist, with the kinds they assume
    by = {r["id"]: r for r in d["rows"]}
    for name, s in d["scenarios"]["switches"].items():
        for i in list(s.get("drop", [])) + list(s.get("retype", {})) + list(s.get("set", {})):
            if i not in by or by[i]["outcome"] != "C":
                errs.append(f"scenario {name}: {i} is not a comparable configuration")
        for i in s.get("add", {}):
            if i not in by or by[i]["outcome"] == "C":
                errs.append(f"scenario {name}: {i} must be a row outside the samples")
    for c in d["screening"]["corrections_after"]:
        if c["id"] not in by:
            errs.append(f"correction for an unknown record {c['id']}")
    # the rows changed after milestone 3: each stands in the file as the list says, and the first list shows the same value
    first = {c["id"]: c for c in d["screening"]["corrections_after"]}
    for c in d["screening"]["closing_corrections"]["rows"]:
        r, f = by.get(c["id"]), first.get(c["id"])
        if not r or (r["n"], r["q"]) != (c["after"]["n"], c["after"]["q"]) or not f or (f["after"]["n"], f["after"]["q"]) != (r["n"], r["q"]) \
                or f.get("at_milestone_3") != c["before"]:
            errs.append(f"closing correction {c['id']}: the row, the list of corrections after the package and the closing list do not agree")
    return errs


# ---------------------------------------------------------------- SCALE.md
def _n(r):
    if r.get("range"):
        return f"{r['range'][0]}–{r['range'][1]}"
    if r["n"] is None:
        return ""
    n = f"{r['n']:,}"
    if r["q"] == "~":
        return "≈" + n
    if r["q"] == ">":
        return ">" + n
    if r["q"] == ">=":
        return f"{n}–{r['upper']:,}" if r.get("upper") is not None else "≥" + n
    if r["q"] == "pk":
        return n + " (peak)"
    if r["q"] == "avg":
        return n + " (mean)"
    return n


def markdown():
    d, s, sm = doc(), stats(), summary()
    cur = {w["id"]: w for w in catalogue.current()}
    o = ["# What the number of agents counts: all 337 records of the catalogue, 17 November 2026", "",
         "Every record of the catalogue with the outcome of its screening, the kind of number it states, the number with its qualifier, the configuration the "
         "number belongs to and the basis of the reading. This is a screening of the whole catalogue, not 337 primary sources read in full: the basis says how "
         "far each reading went. The numbers describe the records of this catalogue; they are not an estimate of a typical swarm in the field.", "",
         "**The rule.** " + d["rule"], "",
         "| Outcome | Records | Meaning |", "|---|---|---|"]
    for k in OUTCOMES:
        o.append(f"| {k} | {s['outcomes'][k]} | {d['outcomes'][k][0].upper() + d['outcomes'][k][1:]} |")
    o += ["", "## The two samples", "",
          "A median is given as an interval where the sample holds bounds: its lower end takes every bound at its lower end, its upper end takes every bound "
          "at its upper end (an unknown upper end ranks above all other values). The composition of the sample is fixed; the interval is not a confidence interval.", "",
          "| Sample | Records | Median | Exact / approximate / peak / bound | From 10 | From 100 | From 1,000 | Largest |", "|---|---|---|---|---|---|---|---|"]
    for t in DRAWN:
        x = s[t]
        cell = lambda k: f"{x['at'][k]['sure']}" + (f" (possibly {x['at'][k]['possible']})" if x["at"][k]["possible"] != x["at"][k]["sure"] else "")
        p = x["precision"]
        o.append(f"| {t} | {x['n']} | {median_text(x['median'])} | {p['exact']} / {p['approximate']} / {p['peak']} / {p['bound']} | {cell(10)} | {cell(100)} | {cell(1000)} | {x['max']:,} |")
    o += ["", "\"From 10\" counts the records whose number is at least 10 even at its lower end; \"possibly\" adds the bounds that could reach the threshold.", ""]
    lt = d["large_teams"]
    o += [f"**Teams of {lt['at_least']:,} or more: {len(lt['records'])}, of them {len(lt['exact'])} exact and {len(lt['approximate'])} approximate.** "
          "\"On the order of 10,000\" is an approximate number and does not establish a team of 10,000 or more.", ""]
    o += [f"- `{k}`: {v}" for k, v in lt["records"].items()]
    o += ["", "**Bounds in the samples.**", ""]
    for t in DRAWN:
        for i in s[t]["bounds"]:
            r = next(x for x in d["rows"] if x["id"] == i)
            o.append(f"- `{i}` ({t}), {_n(r)}: {r['config']}")
    o += ["", "## Chosen scenarios", "", d["scenarios"]["note"], "",
          "| Layer | Switches | Scenarios | Team median | Teams | Society median | Societies |", "|---|---|---|---|---|---|---|"]
    rng = lambda a: str(a[0]) if a[0] == a[1] else f"{a[0]}–{a[1]}"
    base = sm["baseline"]
    o.append(f"| baseline | none | 2 | {rng([base['bounds_at_lower_end']['team']['median'], base['bounds_at_upper_end']['team']['median']])} | {base['bounds_at_lower_end']['team']['records']} | "
             f"{rng([base['bounds_at_lower_end']['society']['median'], base['bounds_at_upper_end']['society']['median']])} | {base['bounds_at_lower_end']['society']['records']} |")
    for name, x in list(sm["layers"].items()) + [("all switches together", sm["all_switches"])]:
        sw = ", ".join(x["switches"]) if isinstance(x.get("switches"), list) else f"all {x['switches']}"
        o.append(f"| {name.replace('_', ' ')} | {sw} | {x['scenarios']} | {rng(x['team']['median_range'])} | {rng(x['team']['record_count_range'])} | "
                 f"{rng(x['society']['median_range'])} | {rng(x['society']['record_count_range'])} |")
    o += ["", "What each switch does:", ""]
    for name, x in d["scenarios"]["switches"].items():
        parts = []
        if x.get("drop"):
            parts.append("leaves out " + ", ".join(f"`{i}`" for i in x["drop"]))
        if x.get("retype"):
            parts.append("; ".join(f"counts `{i}` as a {t}" for i, t in x["retype"].items()))
        if x.get("add"):
            parts.append("adds " + ", ".join(f"`{i}` as a {t} of {n}" for i, (t, n) in x["add"].items()))
        if x.get("set"):
            parts.append("takes " + ", ".join(f"`{i}` as {n}" for i, n in x["set"].items()))
        o.append(f"- `{name}`: " + "; ".join(parts) + ("." if not x.get("why") else ". " + x["why"][0].upper() + x["why"][1:] + "."))
    o += ["", "## Corrections after the screening package", "", d["screening"]["what"], ""]
    for c in d["screening"]["corrections_after"]:
        a = c["after"] if isinstance(c["after"], str) else ", ".join(f"{k} {v}" for k, v in c["after"].items())
        b = ", ".join(f"{k} {v}" for k, v in c["before"].items())
        m3 = c.get("at_milestone_3")
        o.append(f"- `{c['id']}`: {b} → {a}. {c['why'][0].upper() + c['why'][1:]}. Source: {c['source']}."
                 + (f" At milestone 3 the row had n {m3['n']}, q {m3['q']}; see the next section." if m3 else ""))
    cc = d["screening"]["closing_corrections"]
    o += ["", "## Changes after the acceptance of milestone 3", "", cc["what"], ""]
    for c in cc["rows"]:
        o.append(f"- `{c['id']}`: n {c['before']['n']}, q {c['before']['q']} → n {c['after']['n']}, q {c['after']['q']}. {c['why'][0].upper() + c['why'][1:]}. Source: {c['source']}.")
    o += ["", "## Differences from the registry of 3 October 2026", "",
          "Rows whose number is not the one the registry of 3 October kept, each with its reason. The registry itself is unchanged.", ""]
    o += [f"- `{k}`: {v}." for k, v in d["registry_differences"].items()]
    o += ["", "## Basis of a reading", ""]
    o += [f"- `{k}`: {v}." for k, v in d["basis"].items()]
    names = {"C": "Comparable configurations", "O": "Another unit or configuration", "X": "No number in what was read", "U": "Not read beyond the row or the abstract",
             "E": "Outside the count"}
    for oc in OUTCOMES:
        o += ["", f"## {oc}. {names[oc]} ({s['outcomes'][oc]})", ""]
        kinds = [t for t in list(ORDER) + ["excluded"] if rows(t, oc)]
        for t in kinds:
            rs = rows(t, oc)
            if len(kinds) > 1 or oc == "C":
                o += [f"### {t} ({len(rs)})", "", d["types"][t][0].upper() + d["types"][t][1:] + ".", ""]
            for r in sorted(rs, key=lambda r: (r["n"] is None, r["n"] or 0, r["id"])):
                w = cur[r["id"]]
                num = _n(r)
                o.append(f"- `{r['id']}`" + (f", {num}" if num else "") + f": {(w.get('title') or '').strip()} — {r['config']} [{'; '.join(r['basis'])}]")
            o.append("")
        if o[-1] == "":
            o.pop()
    o += ["", "*Generated by `scripts/scale_types.py --write` from `data/scale-2026-11.json`. Do not edit by hand.*", ""]
    return "\n".join(o)


def summary_text():
    return json.dumps(summary(), ensure_ascii=False, indent=1) + "\n"


if __name__ == "__main__":
    if "--write" in sys.argv:
        open(OUT_MD, "w", encoding="utf-8", newline="\n").write(markdown())
        open(OUT_SUMMARY, "w", encoding="utf-8", newline="\n").write(summary_text())
        print("wrote SCALE.md and data/scale-2026-11-summary.json")
    if "--scenarios" in sys.argv:
        dst = sys.argv[sys.argv.index("--scenarios") + 1]
        json.dump({"switches": list(doc()["scenarios"]["switches"]), "scenarios": scenarios()}, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("wrote", dst)
    e = problems()
    if not os.path.exists(OUT_MD) or open(OUT_MD, encoding="utf-8").read() != markdown():
        e.append("SCALE.md is not up to date: run scripts/scale_types.py --write")
    if not os.path.exists(OUT_SUMMARY) or open(OUT_SUMMARY, encoding="utf-8").read() != summary_text():
        e.append("data/scale-2026-11-summary.json is not up to date: run scripts/scale_types.py --write")
    for x in e:
        print("FAIL", x)
    s = stats()
    print(f"scale as of {s['as_of']}: {s['records']} rows for {s['catalogue']} catalogue records; outcomes " + ", ".join(f"{k} {v}" for k, v in s["outcomes"].items()))
    for t in DRAWN:
        x = s[t]
        print(f"  {t}: {x['n']} records, median {median_text(x['median'])}; from 10/100/1000: " +
              ", ".join(f"{x['at'][k]['sure']}" + (f" (possibly {x['at'][k]['possible']})" if x['at'][k]['possible'] != x['at'][k]['sure'] else "") for k in THRESHOLDS) +
              f"; largest {x['max']}; bounds: {', '.join(x['bounds']) or 'none'}")
    sys.exit(1 if e else 0)
