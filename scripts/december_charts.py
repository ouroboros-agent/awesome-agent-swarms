"""The two December charts: SMAT's lead under two controls, and HiddenBench's disclosure contrast.

smat(lang) and echo(lang) return self-contained HTML (markup and scoped CSS, no script) for
lang 'ru' or 'en'. Numbers come from updates/2026-12-22/charts/data.json through
sensitivity.py beside it, so the page and the CSV files share one calculation.
"""
import importlib.util
from html import escape
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[1] / 'updates' / '2026-12-22' / 'charts'
_spec = importlib.util.spec_from_file_location('december_sensitivity', FOLDER / 'sensitivity.py')
calc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(calc)

LOO_SCALE = 30  # points; both controls share it, so switching shows the change of size


def _num(value, ru, places=2, sign=False):
    text = f'{calc.places(value, places):f}'
    if sign and not text.startswith('-'):
        text = '+' + text
    text = text.replace('-', '−')
    return text.replace('.', ',') if ru else text


def _usd(value, ru):
    text = f'{value:,}'
    return '$' + (text.replace(',', '\u202f') if ru else text)


def _pct(value):
    return f'{value}%'


# '&' stands for the chart's own id: nothing here reaches the rest of the page.
_BASE_CSS = '''
&{margin:0;padding:0;min-width:0;color:var(--ink2,#b7bfbb);font:400 15px/1.45 var(--sans,system-ui,sans-serif);letter-spacing:0;text-align:left;font-variant-numeric:tabular-nums}
& *{box-sizing:border-box}
& p,& ul,& ol,& li,& figcaption{margin:0;padding:0}
& ul,& ol{list-style:none}
& .{p}-t1{font:600 clamp(19px,1.6vw,22px)/1.22 var(--display,system-ui,sans-serif);letter-spacing:-.012em;color:var(--ink,#eef2ef);text-wrap:balance}
& .{p}-t2{margin-top:8px;font-size:14px;text-wrap:pretty}
& .{p}-src{margin-top:12px;font-size:12.5px;line-height:1.45;color:var(--ink3,#858e8a);overflow-wrap:anywhere}
& .{p}-src a{color:var(--em,#5fe3b3);text-decoration:underline;text-underline-offset:3px}
@media (prefers-reduced-motion:reduce){& *,& *::after{transition:none!important}}
.rm & *,.rm & *::after{transition:none!important}
'''

_SMAT_CSS = '''
& fieldset{border:0;margin:14px 0 0;padding:0;min-width:0}
& legend{padding:0;margin:0 0 7px;font-size:13px;color:var(--ink3,#858e8a)}
& .sm-opts{display:flex;flex-wrap:wrap;gap:8px}
& .sm-opts label{position:relative;display:inline-flex;align-items:center;min-height:40px;padding:6px 14px;border:1px solid var(--line2,rgba(238,242,239,.16));border-radius:999px;cursor:pointer;font-size:14px;line-height:1.3}
& .sm-opts input{position:absolute;opacity:0;width:1px;height:1px;margin:0;pointer-events:none}
& .sm-opts label:hover{border-color:var(--em,#5fe3b3)}
& .sm-opts label:has(input:checked){border-color:var(--em,#5fe3b3);background:rgba(95,227,179,.14);color:var(--ink,#eef2ef)}
& .sm-opts label:has(input:focus-visible){outline:2px solid var(--em,#5fe3b3);outline-offset:3px}
& .sm-key{display:flex;flex-wrap:wrap;align-items:center;gap:6px 18px;margin-top:16px}
& .sm-big{display:inline-grid;font:600 clamp(38px,4vw,46px)/1.05 var(--display,system-ui,sans-serif);letter-spacing:-.03em;color:var(--ink,#eef2ef);white-space:nowrap}
& .sm-big small{font-size:.36em;font-weight:500;letter-spacing:0;color:var(--ink2,#b7bfbb);margin-left:7px}
& .sm-say{display:grid;flex:1 1 100%;font-size:14px;line-height:1.42;text-wrap:pretty}
& .sm-big>*,& .sm-say>*,& .sm-ref>*,& .sm-note>*,& .sm-diff>*,& .sm-val>*{grid-area:1/1}
& .sm-cost{margin-top:9px;font-size:13px;color:var(--ink3,#858e8a)}
& .sm-u{visibility:hidden}
&:has(.sm-pick-union:checked) .sm-u{visibility:visible}
&:has(.sm-pick-union:checked) .sm-b{visibility:hidden}
& .sm-legend{display:flex;flex-wrap:wrap;gap:6px 16px;margin-top:18px;font-size:12.5px}
& .sm-legend li{display:flex;align-items:center;gap:7px}
& .sm-k{display:block;flex:none}
& .sm-k-best{width:11px;height:11px;border-radius:50%;border:2px solid var(--ink2,#b7bfbb)}
& .sm-k-union{width:3px;height:15px;border-radius:1.5px;background:var(--ink,#eef2ef)}
& .sm-k-smat{width:11px;height:11px;border-radius:50%;background:var(--em,#5fe3b3)}
& .sm-k-lift{width:18px;height:10px;border-radius:2px;background:rgba(238,242,239,.2)}
& .sm-head{margin-top:12px;text-align:right;font-size:12px;color:var(--ink3,#858e8a)}
& .sm-rows{margin-top:4px}
& .sm-row{position:relative;padding:10px 0 4px;border-top:1px solid var(--line,rgba(238,242,239,.09))}
& .sm-row:focus-visible{outline:2px solid var(--em,#5fe3b3);outline-offset:2px;border-radius:4px}
& .sm-line{display:flex;align-items:baseline;gap:9px}
& .sm-name{font-weight:600;color:var(--ink,#eef2ef)}
& .sm-add{font-size:12.5px;color:var(--ink3,#858e8a);white-space:nowrap}
& .sm-diff{display:inline-grid;margin-left:auto;justify-items:end;font-size:16px;font-weight:600;color:var(--ink,#eef2ef);white-space:nowrap}
& .sm-plot{position:relative;height:22px;margin-top:3px;background:repeating-linear-gradient(90deg,rgba(238,242,239,.11) 0 1px,transparent 1px 25%) center/100% 10px no-repeat,linear-gradient(rgba(238,242,239,.11),rgba(238,242,239,.11)) right center/1px 10px no-repeat}
& .sm-plot i{position:absolute;top:50%;display:block}
& .sm-lift{left:var(--b);width:var(--lw);height:10px;margin-top:-5px;border-radius:2px;background:rgba(238,242,239,.13);transition:background-color .4s}
& .sm-gap{left:var(--l1);width:var(--w1);height:3px;margin-top:-1.5px;background:var(--em,#5fe3b3);transition:left .45s ease,width .45s ease,background-color .45s ease}
& .sm-p-best{left:var(--b);width:11px;height:11px;margin:-5.5px 0 0 -5.5px;border-radius:50%;border:2px solid var(--ink2,#b7bfbb);background:var(--bg,#090b0c)}
& .sm-p-union{left:var(--u);width:3px;height:20px;margin:-10px 0 0 -1.5px;border-radius:1.5px;background:var(--ink,#eef2ef);opacity:.55}
& .sm-p-smat{left:var(--s);width:11px;height:11px;margin:-5.5px 0 0 -5.5px;border-radius:50%;background:var(--em,#5fe3b3);box-shadow:0 0 0 2px var(--bg,#090b0c)}
&:has(.sm-pick-union:checked) .sm-gap{left:var(--l2);width:var(--w2)}
&:has(.sm-pick-union:checked) .sm-neg .sm-gap{background:var(--warm,#ffb454)}
&:has(.sm-pick-union:checked) .sm-lift{background:rgba(238,242,239,.26)}
&:has(.sm-pick-union:checked) .sm-p-union{opacity:1}
&:has(.sm-pick-union:checked) .sm-p-best{opacity:.45}
& .sm-tip{position:absolute;left:0;top:calc(100% - 3px);z-index:3;max-width:100%;padding:6px 10px;border:1px solid var(--line2,rgba(238,242,239,.16));border-radius:8px;background:#111615;font-size:13px;color:var(--ink,#eef2ef);opacity:0;pointer-events:none}
& .sm-row:hover .sm-tip,& .sm-row:focus .sm-tip{opacity:1}
& .sm-axis{position:relative;height:18px;margin-top:2px;border-top:1px solid var(--line2,rgba(238,242,239,.16));font-size:12px;color:var(--ink3,#858e8a)}
& .sm-axis span{position:absolute;top:2px;transform:translateX(-50%)}
& .sm-axis span:first-child{transform:none}
& .sm-axis span:last-child{transform:translateX(-100%)}
& .sm-unit{margin-top:3px;font-size:12px;color:var(--ink3,#858e8a)}
& .sm-loo{margin-top:24px}
& .sm-h{font-weight:600;color:var(--ink,#eef2ef)}
& .sm-ref{display:grid;margin-top:2px;font-size:12.5px;color:var(--ink3,#858e8a)}
& .sm-loo ul{display:grid;grid-template-columns:max-content minmax(0,1fr) max-content;column-gap:10px;margin-top:6px}
& .sm-loo li{display:grid;grid-column:1/-1;grid-template-columns:subgrid;align-items:center;min-height:20px;font-size:13.5px;white-space:nowrap}
& .sm-track{position:relative;align-self:stretch}
& .sm-track i{position:absolute;left:0;top:50%;width:var(--v1);height:7px;margin-top:-3.5px;border-radius:0 3px 3px 0;background:#76807b;transition:width .45s ease}
& .sm-track::after{content:'';position:absolute;top:0;bottom:0;left:var(--m1);border-left:1.5px dashed var(--ink2,#b7bfbb);transition:left .45s ease}
&:has(.sm-pick-union:checked) .sm-track i{width:var(--v2)}
&:has(.sm-pick-union:checked) .sm-track::after{left:var(--m2)}
& .sm-val{display:inline-grid;justify-items:end;font-weight:560;color:var(--ink,#eef2ef)}
& .sm-note{display:grid;margin-top:8px;font-size:13.5px;text-wrap:pretty}
& .sm-why{margin-top:20px;font-size:14.5px;line-height:1.52;text-wrap:pretty}
& details{margin-top:18px;border-top:1px solid var(--line2,rgba(238,242,239,.16));border-bottom:1px solid var(--line2,rgba(238,242,239,.16))}
& summary{min-height:44px;padding:12px 2px;cursor:pointer;font-size:14.5px;font-weight:560;color:var(--ink,#eef2ef)}
& summary::marker{color:var(--em,#5fe3b3)}
& summary:hover{color:var(--em,#5fe3b3)}
& summary:focus-visible{outline:2px solid var(--em,#5fe3b3);outline-offset:-2px;border-radius:6px}
& table{width:100%;table-layout:fixed;border-collapse:collapse;font-size:13px;line-height:1.35;color:var(--ink,#eef2ef)}
& caption{padding:2px 0 8px;text-align:left;font-size:12.5px;color:var(--ink3,#858e8a)}
& th,& td{padding:6px 0 6px 4px;border-bottom:1px solid var(--line,rgba(238,242,239,.09));text-align:right;vertical-align:top;font-weight:400}
& thead tr:first-child th:first-child,& tbody th,& tfoot th{width:23%;padding-left:0;text-align:left}
& thead th[colspan]{text-align:center;border-bottom:1px solid var(--line2,rgba(238,242,239,.16))}
& thead th{vertical-align:bottom;font-size:12px;color:var(--ink3,#858e8a)}
& tbody th small,& tfoot th small{display:block;font-size:12px;color:var(--ink3,#858e8a);overflow-wrap:anywhere}
& tfoot th,& tfoot td{border-bottom:0;font-weight:650}
& .sm-nm{display:none}
& .sm-limits{margin:10px 0 14px;font-size:13px}
& .sm-limits li{margin-top:7px}
@media (max-width:359px){& .sm-line{display:grid;grid-template-columns:auto 1fr auto;grid-template-areas:'name . diff' 'add add add'}& .sm-name{grid-area:name}& .sm-add{grid-area:add}& .sm-diff{grid-area:diff}& table{font-size:12.5px}& .sm-nm{display:table-row}& .sm-nm th{width:auto;padding:8px 0 0;border-bottom:0;text-align:left}& .sm-nm small{display:inline;margin-left:8px}& .sm-col1,& tbody th[scope=row],& tfoot th[scope=row]{display:none}}
'''

_ECHO_CSS = '''
& .eh-say{margin-top:12px;font-size:15px;line-height:1.48;color:var(--ink,#eef2ef);text-wrap:pretty}
& table{width:100%;table-layout:fixed;border-collapse:collapse;margin-top:14px}
& thead th{padding:0 8px 8px 0;text-align:left;vertical-align:bottom;font-size:12px;font-weight:500;line-height:1.25;color:var(--ink3,#858e8a)}
& tbody.eh-agents{--c:#8b948f}
& tbody.eh-code{--c:var(--em,#5fe3b3)}
& .eh-g th{padding:15px 0 1px;border-top:1px solid var(--line2,rgba(238,242,239,.16));text-align:left;font-size:12.5px;font-weight:560;color:var(--ink2,#b7bfbb)}
& .eh-g th::before{content:'';display:inline-block;width:8px;height:8px;margin-right:8px;border-radius:2px;background:var(--c)}
& .eh-m th{padding:10px 0 3px;text-align:left;font-size:14px;font-weight:450;line-height:1.35;color:var(--ink,#eef2ef);text-wrap:pretty}
& .eh-v td{padding:0 10px 4px 0;vertical-align:top}
& .eh-v b{display:block;font-size:18px;font-weight:600;line-height:1.3;color:var(--ink,#eef2ef)}
& .eh-v i{display:block;height:4px;border-radius:2px;background:linear-gradient(90deg,var(--c) var(--w),rgba(238,242,239,.09) var(--w))}
& .eh-note{margin-top:13px;font-size:13.5px;line-height:1.5;text-wrap:pretty}
'''


def _style(chart_id, prefix, css):
    return '<style>' + (_BASE_CSS.replace('{p}', prefix) + css).replace('&', '#' + chart_id) + '</style>'


def smat(lang):
    ru = lang == 'ru'

    def tr(r, e):
        return r if ru else e

    def n(value, places=2, sign=False):
        return _num(value, ru, places, sign)

    data = calc.load()
    paper = data['smat']
    result = calc.smat(data)
    rows, mean, total = result['programs'], result['mean'], result['total']
    by = {p['program']: p for p in rows}
    ffmpeg, pandoc = by['FFmpeg'], by['Pandoc']
    behind = [p for p in rows if p['lead_union'] < 0]
    assert all(p['lead_best'] > 0 for p in rows) and [p['program'] for p in behind] == ['GROMACS']
    assert max(max(p['without_best'], p['without_union']) for p in rows) < LOO_SCALE
    loo_best = [p['without_best'] for p in rows]
    group = f'sm-{lang}'

    def swap(cls, best, union, tag='span'):
        return f'<{tag} class="{cls}"><span class="sm-b">{best}</span><span class="sm-u">{union}</span></{tag}>'

    out = [_style('dec-smat', 'sm', _SMAT_CSS), '<figure id="dec-smat">',
           '<figcaption>',
           f'<p class="sm-t1">{tr("Насколько SMAT впереди 16 отдельных попыток", "How far ahead is SMAT of 16 separate attempts?")}</p>',
           '<p class="sm-t2">' + tr(
               'Пять самых трудных программ ProgramBench на GPT-6.2 Sol. Каждую нужно написать заново, не видя кода: 16 агентов порознь против команды SMAT, которая сама добирает участников.',
               'The five hardest ProgramBench programs on GPT-6.2 Sol. Each must be rewritten without seeing its code: 16 agents working alone against a SMAT team that recruits its own members.') + '</p>',
           '</figcaption>',
           f'<fieldset><legend>{tr("Сравнить SMAT", "Compare SMAT")}</legend><div class="sm-opts">',
           f'<label><input type="radio" class="sm-pick-best" name="{group}">{tr("с лучшей из 16", "with the best of 16")}</label>',
           f'<label><input type="radio" class="sm-pick-union" name="{group}" checked>{tr("со всеми 16 вместе", "with all 16")}</label>',
           '</div></fieldset>']

    points = tr('п.&nbsp;п.', 'points')
    out += ['<div class="sm-key">',
            swap('sm-big', f'{n(mean["lead_best"], sign=True)}<small>{points}</small>',
                 f'{n(mean["lead_union"], sign=True)}<small>{points}</small>', 'p'),
            swap('sm-say',
                 tr('Средний по пяти программам отрыв SMAT от лучшей из 16 попыток. Команда впереди на каждой из пяти.',
                    'SMAT’s average lead over the best of 16 attempts on the five programs. The team is ahead on every one.'),
                 tr(f'Средний отрыв от всех 16 вместе: тест засчитан, если его прошла хоть одна попытка. Впереди на четырёх программах, на GROMACS позади на {n(-behind[0]["lead_union"])}.',
                    f'Average lead over all 16 combined: a test counts if any attempt passed it. Ahead on four programs, {n(-behind[0]["lead_union"])} behind on GROMACS.'), 'p'),
            '</div>',
            '<p class="sm-cost">' + tr(
                f'Расходы на пять программ: {_usd(total["cost_smat_budget"], ru)} у SMAT до выбранных точек сравнения, {_usd(total["cost16"], ru)} за независимые попытки (по 16 на каждую программу).',
                f'Across five programs: {_usd(total["cost_smat_budget"], ru)} for SMAT up to the selected checkpoints, {_usd(total["cost16"], ru)} for independent runs (16 per program).') + '</p>']

    out += ['<ul class="sm-legend">',
            f'<li><i class="sm-k sm-k-best"></i>{tr("лучшая из 16", "best of 16")}</li>',
            f'<li><i class="sm-k sm-k-union"></i>{tr("все 16 вместе", "all 16 combined")}</li>',
            '<li><i class="sm-k sm-k-smat"></i>SMAT</li>',
            f'<li><i class="sm-k sm-k-lift"></i>{tr("добавка остальных 15", "added by the other 15")}</li>',
            '</ul>', f'<p class="sm-head">{tr("отрыв SMAT, п. п.", "SMAT’s lead, points")}</p>', '<ol class="sm-rows">']
    for p in rows:
        b, u, s = p['best16'], p['union16'], p['smat_budget']
        neg = ' sm-neg' if p['lead_union'] < 0 else ''
        style = (f'--b:{_pct(b)};--u:{_pct(u)};--s:{_pct(s)};--lw:{_pct(u - b)};--l1:{_pct(b)};--w1:{_pct(s - b)};'
                 f'--l2:{_pct(min(u, s))};--w2:{_pct(abs(s - u))}')
        out.append(
            f'<li class="sm-row{neg}" tabindex="0" style="{style}"><div class="sm-line">'
            f'<span class="sm-name">{escape(p["program"])}</span>'
            f'<span class="sm-add sm-u">{tr("ещё 15 добавили", "other 15 added")} {n(p["union_minus_best"], sign=True)}</span>'
            + swap('sm-diff', n(p['lead_best'], sign=True), n(p['lead_union'], sign=True))
            + '</div><div class="sm-plot" aria-hidden="true"><i class="sm-lift"></i><i class="sm-gap"></i>'
            '<i class="sm-p-best"></i><i class="sm-p-union"></i><i class="sm-p-smat"></i></div>'
            f'<p class="sm-tip">{tr("лучшая", "best")} {n(b)}% · {tr("все 16", "all 16")} {n(u)}% · SMAT {n(s)}%</p></li>')
    out += ['</ol>',
            '<div class="sm-axis" aria-hidden="true">' + ''.join(
                f'<span style="left:{v}%">{v}{"%" if v == 100 else ""}</span>' for v in (0, 25, 50, 75, 100)) + '</div>',
            f'<p class="sm-unit">{tr("Доля пройденных скрытых тестов.", "Share of hidden tests passed.")}</p>']

    mean_style = f'--m1:{mean["lead_best"] / LOO_SCALE * 100:.3f}%;--m2:{mean["lead_union"] / LOO_SCALE * 100:.3f}%'
    out += ['<div class="sm-loo">',
            f'<p class="sm-h">{tr("Среднее, если убрать одну программу", "The average with one program left out")}</p>',
            swap('sm-ref', tr(f'пунктир: среднее по всем пяти, {n(mean["lead_best"])}', f'dashed line: all five, {n(mean["lead_best"])}'),
                 tr(f'пунктир: среднее по всем пяти, {n(mean["lead_union"])}', f'dashed line: all five, {n(mean["lead_union"])}'), 'p'),
            f'<ul style="{mean_style}">']
    for p in rows:
        widths = f'--v1:{p["without_best"] / LOO_SCALE * 100:.3f}%;--v2:{p["without_union"] / LOO_SCALE * 100:.3f}%'
        out.append(f'<li style="{widths}"><span>{tr("без", "without")} {escape(p["program"])}</span>'
                   '<span class="sm-track" aria-hidden="true"><i></i></span>'
                   + swap('sm-val', n(p['without_best']), n(p['without_union'])) + '</li>')
    summed = sum(p['lead_union'] for p in rows)
    out += ['</ul>',
            swap('sm-note',
                 tr(f'Без любой одной программы средний отрыв остаётся между {n(min(loo_best))} и {n(max(loo_best))}.',
                    f'Leave out any one program and the average lead stays between {n(min(loo_best))} and {n(max(loo_best))}.'),
                 tr(f'Без FFmpeg среднее падает с {n(mean["lead_union"])} до {n(ffmpeg["without_union"])}: на эту программу приходится {n(ffmpeg["lead_union"])} из {n(summed)} пункта суммы отрывов.',
                    f'Without FFmpeg the average falls from {n(mean["lead_union"])} to {n(ffmpeg["without_union"])}: this program supplies {n(ffmpeg["lead_union"])} of the {n(summed)} summed points.'), 'p'),
            '</div>']

    out += ['<p class="sm-why">' + tr(
        f'Отрыв от всех 16 вместе меньше отрыва от лучшей ровно на то, что добавляют остальные 15. На Pandoc они проходят много тестов, которых не прошла лучшая ({n(pandoc["union_minus_best"], sign=True)}), и отрыв падает с {n(pandoc["lead_best"])} до {n(pandoc["lead_union"])}. '
        f'На FFmpeg все проходят почти одно и то же (в среднем {n(ffmpeg["mean16"])}%, вместе {n(ffmpeg["union16"])}%), добавка всего {n(ffmpeg["union_minus_best"])}, и отрыв почти не меняется.',
        f'The lead over all 16 is smaller than the lead over the best one by exactly what the other 15 add. On Pandoc they pass many tests the best one missed ({n(pandoc["union_minus_best"], sign=True)}), and the lead drops from {n(pandoc["lead_best"])} to {n(pandoc["lead_union"])}. '
        f'On FFmpeg the attempts pass much the same tests ({n(ffmpeg["mean16"])}% on average, {n(ffmpeg["union16"])}% together), the other 15 add only {n(ffmpeg["union_minus_best"])}, and the lead barely moves.') + '</p>']

    head = [tr('Программа', 'Program'), tr('Лучшая из 16', 'Best of 16'), tr('Все 16 вместе', 'All 16'), 'SMAT']
    out += [f'<details><summary>{tr("Все числа, цены и ограничения", "All numbers, costs and limits")}</summary>',
            '<table>', '<caption>' + tr('Пройденные скрытые тесты, %; отрыв в процентных пунктах. Под названием: расход 16 попыток / расход SMAT.',
                                        'Hidden tests passed, %; leads in percentage points. Under each name: cost of the 16 attempts / cost of SMAT.') + '</caption>',
            '<thead><tr>' + ''.join(f'<th scope="col" rowspan="2"{" class=sm-col1" if i == 0 else ""}>{h}</th>' for i, h in enumerate(head))
            + f'<th scope="colgroup" colspan="2">{tr("Отрыв SMAT от", "SMAT’s lead over")}</th></tr>'
            + f'<tr><th scope="col">{tr("лучшей", "best")}</th><th scope="col">{tr("всех 16", "all 16")}</th></tr></thead><tbody>']
    for p in rows:
        costs = f'{_usd(p["cost16"], ru)} / {_usd(p["cost_smat_budget"], ru)}'
        out.append(f'<tr class="sm-nm"><th colspan="5">{escape(p["program"])} <small>{costs}</small></th></tr>'
                   f'<tr><th scope="row">{escape(p["program"])}<small>{costs}</small></th>'
                   + ''.join(f'<td>{n(p[k])}</td>' for k in ('best16', 'union16', 'smat_budget'))
                   + ''.join(f'<td>{n(p[k], sign=True)}</td>' for k in ('lead_best', 'lead_union')) + '</tr>')
    out += [f'</tbody><tfoot><tr class="sm-nm"><th colspan="5">{tr("Среднее", "Mean")} <small>{_usd(total["cost16"], ru)} / {_usd(total["cost_smat_budget"], ru)}</small></th></tr><tr>'
            f'<th scope="row">{tr("Среднее", "Mean")}<small>{_usd(total["cost16"], ru)} /<br>{_usd(total["cost_smat_budget"], ru)}</small></th>'
            + ''.join(f'<td>{n(mean[k])}</td>' for k in ('best16', 'union16', 'smat_budget'))
            + ''.join(f'<td>{n(mean[k], sign=True)}</td>' for k in ('lead_best', 'lead_union'))
            + '</tr></tfoot></table>']
    gap = paper['gromacs_task_gap']
    later = [p for p in rows if p['smat_3h'] != p['smat_budget']]
    later_ru = ', '.join(f'{p["program"]} {n(p["smat_3h"])}% за {_usd(p["cost_smat_3h"], ru)}' for p in later)
    later_en = ', '.join(f'{n(p["smat_3h"])}% on {p["program"]} for {_usd(p["cost_smat_3h"], ru)}' for p in later)
    limits = [
        tr(f'16 попыток работали по три часа каждая. SMAT взят на 15-минутной отметке с расходом, ближайшим к расходу 16 попыток и не выше его; за все три часа: {later_ru}.',
           f'Each of the 16 attempts ran for three hours. SMAT is read at the 15-minute checkpoint whose cost is closest to theirs without exceeding it; at the full three hours it reached {later_en}.'),
        tr('По одному запуску SMAT на программу: разброс между запусками неизвестен.',
           'SMAT ran once per program, so the spread between runs is unknown.'),
        tr('Лучшую из 16 выбирали по скрытым тестам, которых участники не видят.',
           'The best of 16 was picked by the hidden tests, which no participant sees.'),
        tr('«Все 16 вместе» засчитывает тест, если его прошла хоть одна из программ; одной программы с таким результатом может не быть.',
           '“All 16” counts a test if any of the programs passed it; no single one need reach that score.'),
        tr(f'GROMACS: {gap["failed_for_unmentioned_input_versions"]} из {gap["failed_tests"]} тестов, не пройденных SMAT, требовали старых версий входных файлов, не названных в задании.',
           f'GROMACS: {gap["failed_for_unmentioned_input_versions"]} of the {gap["failed_tests"]} tests SMAT failed needed older input-file versions the task never mentioned.'),
        tr(f'FFmpeg: от 8 к 16 попыткам объединение выросло с {n(paper["ffmpeg_union_8_runs"]["value"])}% до {n(ffmpeg["union16"])}%.',
           f'FFmpeg: going from 8 to 16 attempts raised the union from {n(paper["ffmpeg_union_8_runs"]["value"])}% to {n(ffmpeg["union16"])}%.'),
        tr('Это самые трудные из 200 программ по средним результатам моделей. Статья пока препринт.',
           'These are the hardest of 200 programs by the models’ mean results. The paper is a preprint.'),
    ]
    out += ['<ul class="sm-limits">' + ''.join(f'<li>{x}</li>' for x in limits) + '</ul></details>',
            f'<p class="sm-src">{tr("Данные: таблица 1,", "Data: Table 1,")} <a href="{escape(paper["url"])}">{escape(paper["authors"])}, {escape(paper["title"])}</a>, arXiv:{paper["arxiv"]}.</p>',
            '</figure>']
    return ''.join(out)


def echo(lang):
    ru = lang == 'ru'

    def tr(r, e):
        return r if ru else e

    def n(value, places=1, sign=False):
        return _num(value, ru, places, sign)

    data = calc.load()
    bench = data['hiddenbench']
    methods = {m['id']: m for m in bench['methods']}
    models = bench['models']
    count = range(len(models))
    send_all, filtered = methods['reveal_all']['accuracy'], methods['back_channel']['accuracy']
    margin = min(send_all[i] - max(methods['hint']['accuracy'][i], methods['request']['accuracy'][i]) for i in count)
    extra = [filtered[i] - send_all[i] for i in count]
    assert margin > 0 and min(extra) > 0
    luna = models.index('GPT-6 Luna')
    reworded = bench['reworded_shared_facts']
    tasks = bench['tasks']
    key = f'eh-{lang}'
    labels = {
        'default': tr('Обычное обсуждение', 'Plain discussion'),
        'hint': tr('Подсказка: «сведения у всех могут быть разные»', 'Hint: “you may hold different information”'),
        'request': tr('Просьба: «поделись всем, что знаешь»', 'Request: “share all your information”'),
        'reveal_all': tr('Все факты каждого', 'Every fact from everyone'),
        'back_channel': tr('Только факты, которых кому-то не хватает, по разу', 'Only facts someone lacks, each once'),
    }
    groups = [
        ('eh-agents', tr('Агенты пишут сами, по 1–2 фразы', 'Agents write their own 1–2 sentences'),
         ('default', 'hint', 'request')),
        ('eh-code', tr('Первый раунд: программа вставляет факты', 'Round one: the program pastes the facts'),
         ('reveal_all', 'back_channel')),
    ]
    out = [_style('dec-echo', 'eh', _ECHO_CSS), '<figure id="dec-echo">',
           '<figcaption>',
           f'<p class="eh-t1">{tr("Как факт, известный одному, доходит до остальных", "How a fact that one agent holds reaches the others")}</p>',
           '<p class="eh-t2">' + tr(
               'HiddenBench: в каждой задаче 3–4 агента. Общие для всех факты подталкивают к неверному ответу, а верный виден, только если сложить то, что каждый знает один. В таблице доля голосов за верный ответ, %.',
               'HiddenBench: each task has 3–4 agents. The facts everyone has point to a wrong answer; the right one shows only when what each agent alone knows is pooled. Table: share of votes for the right answer, %.') + '</p>',
           '</figcaption>',
           '<p class="eh-say">' + tr(
               f'Когда факты вставляет программа, на всех четырёх моделях верных голосов хотя бы на {n(margin)} пункта больше, чем с подсказкой или просьбой. Вставка только недостающих фактов добавляет ещё {n(min(extra))}–{n(max(extra))}.',
               f'When a program pastes the facts, all four models get at least {n(margin)} points more correct votes than with a hint or a request. Pasting only the missing facts adds another {n(min(extra))}–{n(max(extra))}.') + '</p>']
    heads = {'Ministral 3 3B': ('Ministral', '3 3B'), 'Gemma 4 E4B': ('Gemma', '4 E4B'),
             'GPT-6 Luna': ('GPT-6', 'Luna'), 'Qwen3.6-Plus': ('Qwen3.6', 'Plus')}
    out += ['<table>', '<thead><tr>']
    for i, model in enumerate(models):
        first, rest = heads[model]
        out.append(f'<th scope="col" id="{key}-c{i}">{escape(first)}<br>{escape(rest)}</th>')
    out.append('</tr></thead>')
    for cls, title, ids in groups:
        out.append(f'<tbody class="{cls}"><tr class="eh-g"><th colspan="4" scope="rowgroup" id="{key}-{cls}">{title}</th></tr>')
        for mid in ids:
            out.append(f'<tr class="eh-m"><th colspan="4" id="{key}-{mid}">{labels[mid]}</th></tr><tr class="eh-v">')
            out += [f'<td headers="{key}-{cls} {key}-{mid} {key}-c{i}"><b>{n(v)}</b><i style="--w:{v}%" aria-hidden="true"></i></td>'
                    for i, v in enumerate(methods[mid]['accuracy'])]
            out.append('</tr>')
        out.append('</tbody>')
    out.append('</table>')
    out += ['<p class="eh-note">' + tr(
        f'Отпечаток (хеш дословного текста) показывает, у кого факт уже есть; недостающий программа публикует для всех один раз. Точность на GPT-6 Luna почти та же, что при вставке всех фактов ({n(filtered[luna])} и {n(send_all[luna])}%), а токенов на решение уходит {n(methods["back_channel"]["tokens_k"][luna])} тыс. вместо {n(methods["reveal_all"]["tokens_k"][luna])} тыс.',
        f'A fingerprint (a hash of the exact text) shows who already has a fact; a missing one is posted once, to everyone. On GPT-6 Luna this scores about the same as pasting every fact ({n(filtered[luna])}% and {n(send_all[luna])}%), with {n(methods["back_channel"]["tokens_k"][luna])}k tokens per decision instead of {n(methods["reveal_all"]["tokens_k"][luna])}k.') + '</p>',
        '<p class="eh-note">' + tr(
            f'Пересказ отпечатки не узнают. Когда общие факты переписали разными словами, фильтр пропускал всё; на Gemma это всё равно дало {n(reworded["back_channel"])}% против {n(reworded["default"])}% без фильтра. Авторы называют это близким к вставке всех фактов.',
            f'Fingerprints miss paraphrases. With the shared facts reworded, the filter let everything through; on Gemma that still gave {n(reworded["back_channel"])}% against {n(reworded["default"])}% without it. The authors call this close to pasting every fact.') + '</p>',
        '<p class="eh-src">' + tr(
            f'{tasks["total"]} задач, по {tasks["sessions_per_task"]} обсуждений из {tasks["rounds"]} раундов на каждую.',
            f'{tasks["total"]} tasks, {tasks["sessions_per_task"]} discussions of {tasks["rounds"]} rounds each.')
        + f' {tr("Таблица 1 и раздел 4.5,", "Table 1 and section 4.5,")} <a href="{escape(bench["url"])}">{escape(bench["authors"])}, More Agents, More Echo</a>, arXiv:{bench["arxiv"]}.</p>',
        '</figure>']
    return ''.join(out)
