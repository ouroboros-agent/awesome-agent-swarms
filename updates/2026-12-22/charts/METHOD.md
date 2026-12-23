# December charts: method

Two charts in the December chapter, built by `scripts/december_charts.py` (`smat(lang)`, `echo(lang)`,
lang `ru`/`en`). Each returns one `<figure>` (`#dec-smat`, `#dec-echo`) with CSS scoped to that id and
no script, so it works from `file://` and with JavaScript off.

## Sources

Both are preprints, read on 22 December 2026. The numbers live in `data.json`.

- Xinglang Zhang et al., *Self-Managing Agent Teams Achieve Collective Intelligence*,
  [arXiv:2612.34628v1](https://arxiv.org/abs/2612.34628v1): Table 1 (ProgramBench), §3.2, Appendix B.2.
- Enhao Huang et al., *More Agents, More Echo*,
  [arXiv:2612.24280v1](https://arxiv.org/abs/2612.24280v1): Table 1 (HiddenBench), §3.3, §4.5.

## SMAT

- Five ProgramBench programs, GPT-6.2 Sol. The measure is the share of hidden tests passed.
- **Best of 16**: the highest score among 16 independent three-hour runs, picked using the hidden tests.
- **All 16** (Union@16): a test counts if any of the 16 programs passed it.
- **SMAT**: the 15-minute checkpoint whose cost is closest to that of the 16 runs without exceeding it
  ("within budget"). One SMAT run per program. The full three-hour values are in the CSV.
- **Lead**: SMAT minus the control, in percentage points. The mean weighs the five programs equally.
  *Leave one out* is the mean of the other four.
- Lead over all 16 = lead over the best − (all 16 − best). The last term is what the other 15 runs add,
  so it is exactly how far the lead moves when the control changes.

| | over best of 16 | over all 16 |
|---|---:|---:|
| mean lead, five programs | 23.598 | 8.356 |
| without FFmpeg | 21.3825 | 2.9475 |
| range over leave-one-out | 21.16 to 26.97 | 2.95 to 10.85 |

FFmpeg supplies 29.99 of the 41.78 summed points over all 16 (71.8%). The chart shows this as
sensitivity to one program. It gives no reason to drop FFmpeg.

## HiddenBench

- 65 tasks (58 with four agents, 7 with three), five sessions per task, five rounds, messages of one or
  two sentences. **Accuracy** is the share of individual votes for the correct option.
- Chart rows and paper labels: plain discussion = Default; hint = Informing Asymmetry; request =
  Share All; every fact from everyone = Reveal-All; only facts someone lacks = Back-channel.
- In the last two, round one is scripted. Reveal-All posts each agent's whole set. Back-channel
  compares 8-byte SHA-256 fingerprints of the verbatim text and posts, to everyone and once, only the
  units that some agent lacks.
- Differences on the chart: Reveal-All beats the better of hint and request by at least 16.6 points on
  every model; Back-channel adds 0.8 to 15.3 points over Reveal-All.
- With every shared fact reworded per agent, fingerprints match nothing. Gemma 4 E4B still goes from
  28.5% to 71.2% (§4.5); the authors call this close to Reveal-All.

## Recompute and check

```sh
python3 -I sensitivity.py                      # rewrite both CSV files
pdftotext -layout 2612.34628v1.pdf DIR/2612.34628.txt
pdftotext -layout 2612.24280v1.pdf DIR/2612.24280.txt
python3 -I sensitivity.py --check --text DIR   # CSVs current; data.json matches the papers' text
```

Differences are computed from the printed two-decimal values and rounded half up. The recomputed means
and cost totals equal the printed ones.

## Limits

One SMAT run per program, so run-to-run spread is unknown. The best of 16 is chosen after the fact.
"All 16" is test counting; no single program need reach that score. On GROMACS, 526 of SMAT's 631
failed tests needed input-file versions the task did not mention (Appendix B.2). Neither paper's results
were reproduced here.
