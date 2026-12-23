#!/usr/bin/env python3
"""SMAT's lead under two controls, and HiddenBench effects, from each paper's Table 1.

    python3 sensitivity.py                  rewrite smat_sensitivity.csv and hiddenbench_effects.csv
    python3 sensitivity.py --check          fail if a CSV is stale or a printed average or total disagrees
    python3 sensitivity.py --check --text DIR
                                            also match data.json against Table 1 in DIR/<arxiv id>.txt
                                            (pdftotext -layout of the arXiv PDF)

The chart module scripts/december_charts.py imports smat() and echo() from this file.
"""
import argparse
import csv
import io
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load():
    return json.loads((HERE / 'data.json').read_text(encoding='utf-8'), parse_float=Decimal)


def places(value, n=2):
    return Decimal(value).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP)


def smat(data):
    """Per-program leads, the five-program means and each mean with one program left out."""
    programs = [dict(p) for p in data['smat']['programs']]
    n = len(programs)
    for p in programs:
        p['union_minus_best'] = p['union16'] - p['best16']
        p['lead_best'] = p['smat_budget'] - p['best16']
        p['lead_union'] = p['smat_budget'] - p['union16']
    mean = {key: sum(Decimal(p[key]) for p in programs) / n
            for key in ('mean16', 'best16', 'union16', 'smat_budget', 'smat_3h', 'lead_best', 'lead_union')}
    total = {key: sum(p[key] for p in programs) for key in ('cost16', 'cost_smat_budget', 'cost_smat_3h')}
    for kind in ('best', 'union'):
        summed = sum(p['lead_' + kind] for p in programs)
        for p in programs:
            p['without_' + kind] = (summed - p['lead_' + kind]) / (n - 1)
            p['share_' + kind] = p['lead_' + kind] / summed * 100
    return {'programs': programs, 'mean': mean, 'total': total}


def echo(data):
    """Accuracy and token cost per method and model, with differences from Default and Reveal-All."""
    bench = data['hiddenbench']
    methods = {m['id']: m for m in bench['methods']}
    out = []
    for i, model in enumerate(bench['models']):
        for m in bench['methods']:
            out.append({'model': model, 'method': m['id'], 'paper_label': m['paper_label'],
                        'accuracy': m['accuracy'][i], 'tokens_k': m['tokens_k'][i],
                        'minus_default': m['accuracy'][i] - methods['default']['accuracy'][i],
                        'minus_reveal_all': m['accuracy'][i] - methods['reveal_all']['accuracy'][i]})
    return out


def table(header, rows):
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator='\n')
    writer.writerow(header)
    writer.writerows(rows)
    return buffer.getvalue()


def smat_csv(data):
    s = smat(data)
    header = ['program', 'mean16_pct', 'best16_pct', 'union16_pct', 'smat_within_budget_pct', 'smat_3h_pct',
              'cost_16_runs_usd', 'cost_smat_within_budget_usd', 'cost_smat_3h_usd', 'union_minus_best_pp',
              'lead_over_best_pp', 'lead_over_union_pp', 'mean_lead_over_best_without_it_pp',
              'mean_lead_over_union_without_it_pp', 'share_of_summed_lead_over_best_pct',
              'share_of_summed_lead_over_union_pct']
    rows = [[p['program']] + [places(p[k]) for k in ('mean16', 'best16', 'union16', 'smat_budget', 'smat_3h')]
            + [p['cost16'], p['cost_smat_budget'], p['cost_smat_3h']]
            + [places(p[k]) for k in ('union_minus_best', 'lead_best', 'lead_union')]
            + [places(p['without_best'], 4), places(p['without_union'], 4), places(p['share_best']),
               places(p['share_union'])]
            for p in s['programs']]
    m = s['mean']
    rows.append(['all five (means; costs are totals)']
                + [places(m[k], 3) for k in ('mean16', 'best16', 'union16', 'smat_budget', 'smat_3h')]
                + [s['total'][k] for k in ('cost16', 'cost_smat_budget', 'cost_smat_3h')]
                + [places(m['union16'] - m['best16'], 3), places(m['lead_best'], 3), places(m['lead_union'], 3),
                   '', '', '', ''])
    return table(header, rows)


def echo_csv(data):
    header = ['model', 'method', 'paper_label', 'accuracy_pct', 'tokens_per_decision_thousands',
              'minus_default_pp', 'minus_reveal_all_pp']
    return table(header, [[r['model'], r['method'], r['paper_label'], places(r['accuracy'], 1),
                           places(r['tokens_k'], 1), places(r['minus_default'], 1),
                           places(r['minus_reveal_all'], 1)] for r in echo(data)])


OUTPUTS = {'smat_sensitivity.csv': smat_csv, 'hiddenbench_effects.csv': echo_csv}


def printed_mismatches(data):
    s, paper = smat(data), data['smat']
    bad = [f'mean {k}: computed {places(s["mean"][k])}, printed {v}'
           for k, v in paper['printed_average'].items() if places(s['mean'][k]) != v]
    bad += [f'total {k}: computed {s["total"][k]}, printed {v}'
            for k, v in paper['printed_total_cost'].items() if s['total'][k] != v]
    return bad


def text_mismatches(data, folder):
    """Compare data.json with the Table 1 rows of the extracted papers."""
    bad = []
    lines = (folder / '2612.34628.txt').read_text(encoding='utf-8').splitlines()
    rows = {'mean16': ('Mean@16', 'cost16'), 'best16': ('Best@16', 'cost16'), 'union16': ('Union@16', 'cost16'),
            'smat_budget': ('SMAT (within budget)', 'cost_smat_budget'), 'smat_3h': ('SMAT (3 h)', 'cost_smat_3h')}
    for key, (label, cost) in rows.items():
        found = next((re.findall(r'(\d+\.\d\d) \(\$(\d+)\)', x) for x in lines
                      if x.startswith(label) and re.search(r'\(\$\d+\)', x)), [])
        want = [(str(places(p[key])), str(p[cost])) for p in data['smat']['programs']]
        if found != want:
            bad.append(f'SMAT Table 1 row {label!r}: {found} != {want}')
    lines = (folder / '2612.24280.txt').read_text(encoding='utf-8').splitlines()
    for m in data['hiddenbench']['methods']:
        label = m['paper_label']
        found = []
        for line in lines:
            if line.strip().startswith(label):
                found = re.findall(r'\d+\.\d', re.sub(r'\([^)]*\)', ' ', line.strip()[len(label):]))
                if len(found) == 12:
                    break
        accuracy, tokens = found[0::3], found[2::3]
        if accuracy != [str(places(v, 1)) for v in m['accuracy']] or tokens != [str(places(v, 1)) for v in m['tokens_k']]:
            bad.append(f'HiddenBench Table 1 row {label!r}: {found}')
    # The numbers the chart takes from running text rather than from Table 1.
    gap, runs8 = data['smat']['gromacs_task_gap'], data['smat']['ffmpeg_union_8_runs']['value']
    reworded = data['hiddenbench']['reworded_shared_facts']
    phrases = {'2612.34628.txt': [f'from {places(runs8)}%', f'{gap["failed_for_unmentioned_input_versions"]} (',
                                  f'{gap["failed_tests"]} failures'],
               '2612.24280.txt': [f'{places(reworded["default"], 1)}% to {places(reworded["back_channel"], 1)}%']}
    for name, wanted in phrases.items():
        text = (folder / name).read_text(encoding='utf-8')
        bad += [f'{name}: no {phrase!r} in the text' for phrase in wanted if phrase not in text]
    return bad


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--check', action='store_true', help='verify instead of writing the CSV files')
    parser.add_argument('--text', type=Path, help='folder with the extracted paper texts')
    args = parser.parse_args()
    data = load()
    bad = printed_mismatches(data)
    if args.text:
        bad += text_mismatches(data, args.text)
    for name, build in OUTPUTS.items():
        path, fresh = HERE / name, build(data)
        if not args.check:
            path.write_text(fresh, encoding='utf-8')
            print('wrote', name)
        elif not path.exists() or path.read_text(encoding='utf-8') != fresh:
            bad.append(f'{name} is stale or missing')
    for line in bad:
        print('MISMATCH:', line, file=sys.stderr)
    s = smat(data)
    ffmpeg = next(p for p in s['programs'] if p['program'] == 'FFmpeg')
    print(f'SMAT lead, five-program mean: {places(s["mean"]["lead_best"], 3)} pp over best-of-16, '
          f'{places(s["mean"]["lead_union"], 3)} pp over union-of-16; without FFmpeg '
          f'{places(ffmpeg["without_best"], 4)} and {places(ffmpeg["without_union"], 4)}.')
    print('FAILED' if bad else 'OK')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
