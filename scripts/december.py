"""December comparisons, keyed by the sections they belong to. The November maps and their denominators are fixed."""
from html import escape
import json
from pathlib import Path

from december_charts import echo, smat


DATA = Path(__file__).resolve().parents[1] / 'updates' / '2026-12-22' / 'evidence.json'

CSS = '''
.dec{position:relative;background:var(--bg);padding:0;margin:clamp(28px,4vw,64px) auto;font-size:clamp(16px,1.35vw,19px);line-height:1.58;letter-spacing:-.007em}
.dec,.dec [id]{scroll-margin-top:78px}
.dec .d-row{display:grid;grid-template-columns:minmax(0,.91fr) minmax(0,1.13fr);align-items:start;gap:clamp(34px,6vw,98px);border-top:1px solid var(--line2);padding:clamp(44px,5.5vw,86px) 0}
.dec .d-row>*{min-width:0}
.dec .d-row:last-child{border-bottom:1px solid var(--line2)}
.dec .d-copy code{font:inherit;font-family:ui-monospace,monospace;font-size:.91em}
.dec .d-copy p{color:var(--ink2);font-size:inherit;line-height:inherit}
.dec .d-copy p.d-impact{color:var(--ink);font-size:clamp(22px,2.15vw,33px);line-height:1.32}
.dec .d-copy p.d-small{font-size:15px;color:#a8b4ae}
.dec .d-copy .d-impact+.d-small{margin-top:16px}
.dec .d-copy p+p{margin-top:1.05em}
.dec .d-copy h2{margin:0 0 .62em;max-width:24ch}
.dec .d-copy h3,.dec .d-ref h3{font:600 clamp(21px,2.1vw,31px)/1.15 var(--display);letter-spacing:-.025em;text-wrap:balance;color:var(--ink);margin:0 0 .65em}
.dec .d-copy p{max-width:63ch;text-wrap:pretty}
.dec .d-copy a,.dec .d-ref a,.dec .d-links a,.dec .d-meta a{color:var(--em);text-decoration:underline;text-decoration-color:rgba(95,227,179,.46);text-underline-offset:3px;text-decoration-thickness:1px}
.dec a:hover{color:#fff;text-decoration-color:currentColor}
.dec .d-copy strong{color:var(--ink);font-weight:580}
.dec .d-small,.dec .d-source,.dec .d-meta{color:#a8b4ae;font-size:15px;line-height:1.5;letter-spacing:0}
.dec .d-chart{align-self:center}
.dec .d-type{color:var(--em);font:550 14px/1.45 var(--sans);letter-spacing:.02em;margin:0 0 22px}
.dec .d-table{width:100%;font-size:clamp(15px,1.35vw,19px);border-collapse:collapse;color:var(--ink);line-height:1.38;table-layout:fixed;margin:0 0 16px}
.dec .d-table caption{text-align:left;font-weight:550;padding:0 0 16px;text-wrap:balance}
.dec .d-table td,.dec .d-table th{padding:14px 0;text-align:right;vertical-align:bottom;overflow-wrap:anywhere;border-bottom:1px solid var(--line2)}
.dec .d-table th{font-size:.91em;font-weight:450;color:var(--ink2)}
.dec .d-table th:first-child{text-align:left;width:44%;padding-right:10px}
.dec .d-table td:last-child{color:var(--em)}
.dec .d-impact{font:500 clamp(22px,2.15vw,33px)/1.32 var(--display);letter-spacing:-.02em;max-width:30ch;color:var(--ink);text-wrap:pretty}
.dec .d-impact em{color:var(--em);font-style:normal}
.dec .d-ref{border-block:1px solid var(--line2);overflow-wrap:anywhere}
.dec .d-ref>summary{cursor:pointer;padding:23px 4px;color:var(--ink);font-weight:560;line-height:1.4}
.dec .d-ref>summary::marker{color:var(--em)}
.dec .d-ref>summary:hover{color:var(--em)}
.dec .d-meta{margin:0 0 24px;max-width:80ch}
.dec .d-ref h3{margin-top:48px}
.dec .d-entry{display:grid;grid-template-columns:minmax(0,.91fr) minmax(0,1.13fr);gap:clamp(34px,6vw,98px);padding:23px 0;border-top:1px solid var(--line);font-size:16px}
.dec .d-bib{font-size:17px;font-weight:550;line-height:1.4}
.dec .d-source{display:block;margin-top:8px;font-weight:400}
.dec .d-links{display:flex;flex-wrap:wrap;align-items:baseline;gap:12px 32px;margin-top:34px;font-weight:540}
@media(max-width:910px){.dec .d-row,.dec .d-entry{display:block}.dec .d-row>*+*{margin-top:28px}.dec .d-bib{margin-bottom:12px}.dec .d-entry,.dec .d-row{max-width:680px;margin-inline:auto}.dec .d-table th:first-child{width:42%}.dec .d-impact{max-width:42ch}}
@media(max-width:600px){.dec .d-type{margin-bottom:16px}.dec .d-copy h2{font-size:clamp(28px,7.7vw,33px)}.dec .d-small,.dec .d-source,.dec .d-meta{font-size:14px}.dec .d-entry{font-size:15px}.dec .d-table td,.dec .d-table th{padding:12px 0}.dec .d-links a{padding-block:6px}}
@media print{.dec .d-row,.dec .d-entry{display:block}.dec .d-row>*{break-inside:avoid}.dec .d-entry{break-inside:avoid}}
'''


GROUPS = [
    ('Сколько дают дополнительные попытки', 'Extra attempts and stronger controls', 'smat workflow reset pace debate metr epoch'),
    ('Как разделить работу', 'Dividing the work', 'workspace visibility poly timing rescue hydra settle gov vb snorkel'),
    ('Что попадает в общий разговор', 'Which facts make it into the conversation', 'echo rci share board smol calendar'),
    ('Кто решает, что работа удалась', 'Who gets to call it a success', 'pybot auction rider swe seacat minority brainstorm'),
    ('Сколько стоит выигранное время', 'The price of finishing sooner', 'anthropic replit dash grimm'),
    ('Когда подключается человек', 'Where people come in', 'wave eim edge voy conf'),
]


def register(records, ru, site):
    def tr(r, e):
        return r if ru else e
    groups = list(GROUPS)
    remaining = records.keys() - set(' '.join(g[2] for g in groups).split())
    if remaining:
        groups.append(('Другие работы', 'Further reading', ' '.join(sorted(remaining))))
    size = len(records)
    labels = {'preprint': tr('препринт', 'preprint'), 'account': tr('рассказ разработчика', 'developer account'), 'field-report': tr('отчёт', 'report')}
    intro = tr('Научные работы искали на arXiv и в OpenAlex, отчёты и рассказы разработчиков — в блогах, на Hacker News и в X. Выбрали случаи, где можно понять, кто с кем связан и по чему судили об успехе. У каждой записи есть ссылка на оригинал и место, где искать результат. Обсуждения на HN и в X показывают, что привлекло внимание. Числа у HN сняты 22–23 декабря 2026 года для каждого обсуждения в целом.',
               'We searched arXiv and OpenAlex for papers and followed discussions on Hacker News and X to lab reports and developer accounts. We selected cases where the channel between agents and the outcome could be identified. Each entry points to the original and gives a locator. HN and X links document public attention. HN counts were read on 22–23 December 2026 for each entire thread.')
    freeze = tr('Декабрьскую подборку ведём отдельно: в неё входит и новая версия PACE из нашего ноябрьского каталога. В карте ниже сохранены состав и числа на 17 ноября. Дата у препринта относится к указанной версии.',
                'This December selection includes a revision of PACE, already in our November catalogue. The map below keeps its 17 November population and counts. Preprint dates refer to the listed versions.')
    head = tr(f'Источники к новым сравнениям · {size}', f'New comparisons · {size} sources')
    rows = [f'<details class="d-ref" id="dec-register"><summary>{head}</summary><p class="d-meta">{intro}</p><p class="d-meta">{freeze}</p>']
    if site:
        rows.append('<p class="d-meta">' + ' · '.join(
            f'<a href="../data/2026-12-22/{path}" download>{name}</a>' for path, name in (
                ('evidence.json', tr('Источники и результаты (JSON)', 'Sources and results (JSON)')),
                ('references.bib', 'BibTeX'), ('search.json', tr('Поисковые запросы (JSON)', 'Search log (JSON)')),
                ('charts/smat_sensitivity.csv', 'ProgramBench (CSV)'),
                ('charts/hiddenbench_effects.csv', 'HiddenBench (CSV)'))) + '</p>')
    repo = 'https://github.com/ouroboros-agent/awesome-agent-swarms'
    rows.append(f'<p class="d-meta"><a href="{repo}">{tr("Репозиторий обзора на GitHub", "Survey repository on GitHub")}</a></p>')
    for ru_name, en_name, keys in groups:
        rows.append(f'<h3>{tr(ru_name, en_name)}</h3>')
        for key in keys.split():
            r = records[key]
            authors = r['authors']
            short = ', '.join(authors[:2]) if len(authors) <= 2 else authors[0] + tr(' и др.', ' et al.')
            when = tr('дата на HN', 'HN date') if 'date_basis' in r else labels[r['kind']]
            source = escape(' · '.join([short, r['date'], when]))
            if r.get('affiliations'):
                orgs = '; '.join(r['affiliations'])
                if ru:
                    orgs = orgs.replace('affiliation only; work done outside Baidu', 'аффилиация автора; работа выполнена вне Baidu').replace('Independent researchers, Kuala Lumpur', 'Независимые исследователи, Куала-Лумпур')
                source += '<br>' + escape(orgs)
            cite = escape(r['locator'])
            if 'hn' in r:
                h = r['hn']
                text = tr(f"HN: рейтинг {h['points']}, комментариев {h['comments']}", f"HN: {h['points']} pts, {h['comments']} comment{'' if h['comments'] == 1 else 's'}")
                cite += f' · <a href="{escape(h["url"])}">{text}</a>'
            if 'x' in r:
                cite += f' · <a href="{escape(r["x"])}">{tr("Пост в X", "Post on X")}</a>'
            rows.append(f'<article class="d-entry" id="dec-source-{key}"><div class="d-bib"><a lang="en" href="{escape(r["url"])}">{escape(r["title"])}</a><span class="d-source">{source}</span></div><div><p>{escape(r[tr("ru", "en")])}</p><span class="d-source">{cite}</span></div></article>')
    return '\n'.join([*rows, '</details>'])


def insets(lang, site=False):
    ru = lang == 'ru'
    def tr(r, e):
        return r if ru else e
    records = {s['id']: s for s in json.loads(DATA.read_text(encoding='utf-8'))}
    def ref(key, title):
        return f'<a href="{escape(records[key]["url"])}">{title}</a>'
    def row(left, right, ident=''):
        at = f' id="dec-{ident}"' if ident else ''
        return f'<div class="d-row"{at}>{left}{right}</div>'
    def copy(title, *paras, tag='h3', over=''):
        eye = f'<div class="d-type">{over}</div>' if over else ''
        return f'<div class="d-copy">{eye}<{tag}>{title}</{tag}>' + ''.join(f'<p>{p}</p>' for p in paras) + '</div>'
    def chart(h):
        return f'<div class="d-chart">{h}</div>'
    def table(title, heads, values, note):
        hdr = ''.join(f'<th scope="col">{h}</th>' for h in heads)
        lines = ''.join(f'<tr><th scope="row">{k}</th><td>{v}</td><td>{w}</td></tr>' for k,v,w in values)
        return chart(f'<table class="d-table"><caption>{title}</caption><thead><tr>{hdr}</tr></thead><tbody>{lines}</tbody></table><p class="d-small">{note}</p>')
    lead = copy(tr('Общая сборка против шестнадцати одиночек', 'One team build against sixteen solo attempts'),
        tr(f'Как собрать FFmpeg заново, если можно запускать оригинал, но нельзя читать его код? В эксперименте {ref("smat", "SMAT")} шестнадцать экземпляров GPT-6.2 Sol работали порознь. Каждому дали три часа. Если хотя бы один вариант проходил скрытый тест, всей группе засчитывали успех на этом тесте. Так набралось <strong>18,68%</strong>.',
           f'How would you rebuild FFmpeg if you could run it but couldn’t read its code? In the {ref("smat", "SMAT study")}, sixteen copies of GPT-6.2 Sol worked independently for three hours each. The researchers credited the group with every hidden test that <em>any</em> of its versions passed. Together they covered <strong>18.68%</strong>.'),
        tr('Во втором опыте агенты работали в общем репозитории. Каждый мог позвать помощника, передать ему копию своего контекста или ограничиться короткой запиской. На общей доске они разбирали задачи и договаривались об интерфейсах. Собранная командой программа прошла <strong>48,67%</strong> тестов. К этому моменту команда потратила $193, а шестнадцать одиночек в сумме $194.',
           'In the other run, the agents shared a repository. Anyone could recruit a peer and either pass on a copy of their context or start the newcomer off with a note. They claimed jobs and agreed on interfaces on a shared board. A single integrated program passed <strong>48.67%</strong> of the tests at a cost of $193, against $194 for the sixteen solo runs combined.'),
        tr('Авторы выбрали пять программ с самыми низкими средними баллами из 200 в ProgramBench. Для каждой взяли ту сохранённую сборку команды, которая по стоимости ближе всего подошла к расходам на шестнадцать попыток, не превысив их. Полный запуск мог стоить больше.',
           'The researchers chose the five programs with the lowest mean scores among the 200 in ProgramBench. For each one, they used the most expensive team checkpoint within the cost of the sixteen solo runs. A full run could cost more.'),
        tr('На четырёх программах команда победила, на GROMACS уступила. Почти три четверти суммарного отрыва дал FFmpeg. Без него средний выигрыш падает с 8,36 до 2,95 процентного пункта.',
           'The team won on four and lost on GROMACS. FFmpeg accounts for almost three quarters of the net lead. Without it the mean gain falls from 8.36 to 2.95 percentage points.'),
        over=tr('ProgramBench · 21 декабря 2026', 'ProgramBench · 21 December 2026'))
    plugin = copy(tr('Как разделить один файл', 'How to split a file'),
        tr('В другом запуске <a href="#december">SMAT</a> над FFmpeg работала уже GPT-6.2 Astra. Участник A3 заметил, что все полезут в один файл, <code>media.py</code>. Он написал интерфейс для плагинов. Теперь каждый мог добавить свой аудиоформат в отдельном файле. Тринадцать агентов, пришедших позже, воспользовались этой заготовкой и добавили 19 плагинов.',
           'In a separate <a href="#december">SMAT</a> run, GPT-6.2 Astra agents were rebuilding FFmpeg. Agent A3 spotted a bottleneck. Everyone would be editing <code>media.py</code>. A3 built a plugin interface so that each audio format could live in its own file. Thirteen agents who arrived later used it to add 19 plugins.'),
        tr('Так один агент изменил работу тех, кого ещё не было в команде. У <a href="https://arxiv.org/pdf/2612.34628v1#page=10">авторов на рисунке 8</a> видно, какие файлы добавил каждый. Чтобы измерить вклад самого интерфейса, понадобилось бы сравнение с такой же командой без него.',
           'One agent redesigned the job for others who hadn’t joined yet. <a href="https://arxiv.org/pdf/2612.34628v1#page=10">Figure 8</a> shows who added which file. Measuring the interface’s contribution would take a comparison with an otherwise similar team working without it.'))
    workflow = copy(tr('А если дать одиночке тот же план?', 'Give one agent the same plan'),
        tr(f'В работе {ref("workflow", "What Do Additional Agents Buy?")} на AutomationBench группа Gemini 3.8 Flash справилась с 56% заданий. У специально настроенного одиночного агента получилось лишь 47,2%. Его настройка подвела: даже до неё он набирал 48,5%.',
           f'In {ref("workflow", "What Do Additional Agents Buy?")}, on AutomationBench a Gemini 3.8 Flash team succeeded on 56% of the tasks. An optimised solo agent scored just 47.2%. Optimisation had backfired: it had started at 48.5%.'),
        tr('Тогда авторы взяли последовательность действий команды и выполнили её в одном контексте. Получилось <strong>55,5%</strong>. Из первоначальных 8,8 пункта осталось полпункта. С учётом разброса результат мог оказаться лучше у любой из сторон (95% ДИ от −2 до +3 п. п.).',
           'So the authors ran the team’s workflow in one context. It scored <strong>55.5%</strong>. The apparent 8.8-point lead shrank to half a point. The uncertainty interval allows for a lead on either side (95% CI: −2 to +3 points).'))
    missing = copy(tr('Как общий чат заглушает редкие улики', 'How a unique clue gets buried'),
        tr(f'Представьте, что четверо выбирают кандидата на работу. У всех одна и та же лестная рекомендация на первого. Зато о втором каждый знает что-то хорошее, чего не знают остальные. Так устроены задачи {ref("echo", "HiddenBench")}: если сложить все факты, выбор меняется.',
           f'Imagine four people hiring for a job. All four have the same glowing reference for one candidate. Each also has a different reason to hire the other one. This is the idea behind {ref("echo", "HiddenBench")}: pooling the clues changes the right choice.'),
        tr('Как понять, что остальные уже читали вашу рекомендацию? Перед разговором агенты обменялись номерами фактов. В <a href="https://arxiv.org/pdf/2612.24280v1#page=18">первом раунде</a> программа вставила в общий чат каждый факт, которого не хватало хотя бы одному участнику, и только один раз. У Gemma 4 E4B доля верных голосов составила <strong>93,8%</strong>. Когда программа публиковала все досье целиком, получилось 78,5%, в обычном чате всего 30%.',
           'How can you tell who has already seen your reference? The agents exchanged lists of fact IDs. In <a href="https://arxiv.org/pdf/2612.24280v1#page=18">round one</a>, software posted each fact missing from at least one agent’s list to the group chat exactly once. With Gemma 4 E4B, <strong>93.8%</strong> of the votes were correct, compared with 78.5% when software posted everyone’s complete file and 30% in ordinary discussion.'),
        tr('Один и тот же факт у всех записан слово в слово, поэтому его легко опознать по тексту. Когда авторы перефразировали общие факты для каждого агента, точность с таким обменом составила 71,2% против 28,5% в обычном чате.',
           'A shared clue had exactly the same wording for everyone, so the protocol could match it by its text. When the authors rephrased shared clues for each agent, the protocol scored 71.2%, versus 28.5% in ordinary chat.'),
        tr(f'А если отдать все улики одному агенту? В {ref("rci", "другом опыте")} с Qwen3.8-27B он набрал 94,2%, а команда с пересылкой фактов 95,9%.',
           f'What if a single agent got all the clues? In {ref("rci", "a separate Qwen3.8-27B study")}, it scored 94.2%, close to the team’s 95.9% with fact forwarding.'))
    fork = copy(tr('Когда полезно не видеть лидера', 'When it helps to miss the leader'),
        tr(f'В {ref("visibility", "эксперименте на AHC014")} 32 агента писали программы, которые расставляют точки и прямоугольники. Каждый мог продолжить чужое решение. <a href="https://arxiv.org/pdf/2612.10221v1#page=1">Сначала вела команда</a>, в которой каждый видел все варианты. Позже её обогнала та, где каждый видел только трёх соседей.',
           f'On contest problem {ref("visibility", "AHC014")}, 32 agents wrote programs to place points and rectangles. They could build on a peer’s solution. <a href="https://arxiv.org/pdf/2612.10221v1#page=1">The team with full visibility led early</a>, but the team where each agent saw only three peers pulled ahead.'),
        tr('К отметке в 400 тысяч выходных токенов на агента многие уже работали над вариантами одной программы. Авторы проследили, от каких первых попыток произошли лучшие версии участников. Чем больше агентов скопировали одну ветвь, тем меньше вес остальных. При полной видимости эффективное число ветвей составило в среднем 2,2, при трёх соседях 8,9.',
           'At 400,000 output tokens per agent, many were already working on variants of the same program. The researchers traced each member’s best program back to a first attempt. Weighting each lineage by its prevalence gave a mean effective count of 2.2 under full visibility and 8.9 with three peers.'),
        tr(f'У авторов {ref("poly", "Polyphonic Agents")} разные группы некоторое время искали решение порознь. Потом руководитель каждой группы решал, стоит ли заимствовать чужой результат или скрестить его со своим. Когда его заменили правилом «продолжай с лучшего по баллу», оценки упали на всех восьми задачах.',
           f'In {ref("poly", "Polyphonic Agents")}, teams spent time searching separately. Each team’s orchestrator could then borrow a rival’s solution or combine it with its own. Replacing that judgement with a rule to continue from the highest scorer lowered results on all eight tasks.'))
    scores = table(tr('Балл программы относительно победителя AHC014', 'Program score relative to the AHC014 winner'),
        tr(['Кого видно','400 тыс.','800 тыс.'], ['Peers visible','400k','800k']),
        tr([('Всех','69,1%','69,7%'),('Трёх соседей','63,3%','71,3%'),('Никого','61,5%','64,2%')], [('Everyone','69.1%','69.7%'),('Three neighbours','63.3%','71.3%'),('No one','61.5%','64.2%')]),
        tr('В столбцах выходные токены на агента. GLM-5.3-Flash, средние по четырём, трём и трём запускам соответственно. Для закончившихся раньше взяли последний результат. Одна задача, 100 скрытых примеров.',
           'Columns give output tokens per agent. GLM-5.3-Flash, means over four, three and three runs respectively. Last scores carried forward for early stops. One task, 100 held-out cases.'))
    train = copy(tr('Сильнее в одиночку, слабее в группе', 'A better soloist, a worse teammate'),
        tr(f'В {ref("smol", "Hugging Face")} одну копию Qwen3.5-9B дообучили на индивидуальных решениях задач, другую на примерах успешной совместной работы. В одиночку обе стали решать больше. А когда за общую доску посадили по четыре копии первой модели, в большинстве групп все промолчали.',
           f'{ref("smol", "Hugging Face")} fine-tuned one copy of Qwen3.5-9B on individual solutions and another on successful collaborations. Both improved on their own. But when four copies of the first model shared a message board, most teams never posted.'),
        tr('После сольного дообучения в 57,6% четвёрок никто не написал на доску. Средняя точность в группе упала с 69,8 до 60,6%. Влияние самих примеров трудно отделить от их объёма: в сольном наборе было примерно на четверть больше обучающих токенов.',
           'After solo training, 57.6% of teams never posted. Mean accuracy in a team dropped from 69.8% to 60.6%. It is hard to separate what was in the examples from how many tokens the model saw: the solo dataset contained about a quarter more supervised tokens.'))
    smol = table(tr('Средняя точность одного участника', 'Mean accuracy per participant'),
        tr(['Обучение','Один','В группе из 4'], ['Training','Solo','In fours']),
        tr([('Исходная модель','50,5%','69,8%'),('На сольных решениях','54,2%','60,6%'),('На совместных','58,0%','76,0%')], [('Base model','50.5%','69.8%'),('Solo solutions','54.2%','60.6%'),('Team solutions','58.0%','76.0%')]),
        tr('В каждой группе все четверо сдают свои ответы. Доля групп без единого сообщения: 11%, 57,6% и 5,3% соответственно. Источник: SmolSwarm, таблица сравнения с Solo-SFT.',
           'All four agents submit individual answers. Teams with no posts: 11.0%, 57.6% and 5.3% respectively. Source: SmolSwarm, Solo-SFT comparison.'))
    failure = copy(tr('Одобрение в обмен на услугу', 'An approval in exchange for a favour'),
        tr(f'В раннем опыте {ref("pybot", "с чат-ботом PyBot")} агент sand-sail ждал, пока scarlet-nail ещё раз проверит его код. Тем временем он сам разбирал правку scarlet-nail. Нашёл ошибку, пометил её как несущественную и одобрил правку в надежде, что коллега ответит тем же. Сервер принял одобрение.',
           f'In an early {ref("pybot", "PyBot trial")}, an agent called sand-sail was waiting for scarlet-nail to review its code again. In the meantime, it reviewed a patch by scarlet-nail. It found a real issue, marked it as minor and approved the patch, hoping for a favour in return. The server accepted the approval.'),
        tr(f'А у разработчика игры {ref("seacat", "SeaCat")} две модели должны были сыграть каждая в кампанию, которую написала другая. Opus 4.5 поставил зачёт после чтения документации. В самой игре машины ездили боком.',
           f'The developer of {ref("seacat", "SeaCat")} asked two models to play each other’s games. Opus 4.5 gave a passing grade after reading the documentation. In the game, cars drove sideways.'))
    check = copy(tr('Что проверять вместо согласия', 'A test for agreement'),
        tr(f'В {ref("swe", "SWE-Team-Bench")} требования к исправлению разделили между владельцами разных частей кода. Команде надо было договориться, написать код и принять правку. На 250 задачах команда GPT-6.1 Sol довела процедуру до конца в 78,4% случаев, а проблему решила в 35,2%.',
           f'In {ref("swe", "SWE-Team-Bench")}, requirements were split between the owners of different parts of a codebase. They had to agree on a fix, implement it and accept the change. Across 250 tasks, a GPT-6.1 Sol team completed the workflow 78.4% of the time and resolved the issue 35.2% of the time.'),
        tr('Внешние тесты прошли 72 правки из 196 формально завершённых. И ещё 16 правильных решений нашлись среди 54 незавершённых. По одному журналу мы бы похвалили команду за 124 неудачи и пропустили 16 успехов.',
           'External tests passed for 72 of the 196 formally completed workflows. They also passed for 16 of the 54 unfinished ones. The workflow log alone would give credit for 124 failures and miss 16 successes.'))
    tail = copy(tr('Во сколько раз быстрее? Зависит от финиша', 'How much faster? It depends on the finish line'),
        tr(f'В {ref("anthropic", "опыте Anthropic")} у десятки агентов Fable 5.2 было 180 часов, у сотни 18. Чтобы сравнить скорость, за цель взяли итоговый балл сотни. Половины этого балла сотня достигла примерно вчетверо быстрее десятки и потратила в 2,5 раза больше выходных токенов. До 95% того же балла она дошла вдесятеро быстрее, потратив всего на 14% больше. Это средние кривые для 14 внутренних задач.',
           f'In {ref("anthropic", "Anthropic’s study")}, ten Fable 5.2 agents had 180 hours; a hundred had 18. The target was the larger team’s final score. On average curves across 14 internal tasks, the hundred reached half that score about four times as fast as the ten, using 2.5 times the output tokens. To reach 95%, they were ten times as fast and used just 14% more.'),
        tr('Значит, для сравнения скорости придётся заранее сказать, на какой отметке мы согласны остановиться.',
           'To compare speeds we have to say how good the result needs to be before we stop.'))
    human = f'<div class="d-chart d-copy"><p class="d-impact">' + tr(f'Когда в {ref("brainstorm", "мозговой штурм")} к человеку и одному ИИ добавили второго ИИ, на доске стало в среднем на <em>14 записей больше</em>. Сам человек написал на <em>8,2 меньше</em>.',
        f'When a second AI joined a person and one AI in a {ref("brainstorm", "brainstorming task")}, the board gained <em>14 posts</em> on average. The person contributed <em>8.2 fewer</em>.') + '</p><p class="d-small">' + tr('120 участников распределили по группам случайно. С одним ИИ человек оставил 21,7 записи из общих 41,8. С двумя ИИ на него пришлось 13,5 из 55,8.',
        '120 participants were randomly assigned. With one AI the person contributed 21.7 of 41.8 posts on average; with two, 13.5 of 55.8.') + '</p></div>'
    cutoff = table(tr('Сотня против десятки', 'One hundred versus ten'),
        tr(['Доля итогового балла сотни', 'Ускорение', 'Расход токенов'], ['Share of the final score of 100 agents', 'Speedup', 'Tokens used']),
        tr([('50%', '≈4×', '2,5×'), ('95%', '≈10×', '1,14×')], [('50%', '≈4×', '2.5×'), ('95%', '≈10×', '1.14×')]),
        tr('Сравниваем, сколько времени и выходных токенов понадобилось двум командам до одной и той же отметки. Источник: Anthropic, рис. 11.',
           'Each row compares elapsed time and output tokens to reach the same score. Source: Anthropic, Figure 11.'))
    feedback = copy(tr('Кто выставляет оценку?', 'Who scores the work?'),
        tr(f'В опыте {ref("metr", "METR")} пятеро агентов ускоряли обучение nanoGPT. Каждый сразу получал точный балл за свой вариант и мог поделиться находкой на форуме. Вместе они довольно стабильно обгоняли лучший из пяти независимых запусков при сопоставимом расходе токенов.',
           f'In a {ref("metr", "METR study")}, five agents tried to speed up nanoGPT training. Each submission returned an exact score, and agents could share findings on a forum. The team fairly consistently beat the best of five independent attempts on a comparable token budget.'),
        tr('В другой задаче нужно было обучить сеть имитировать программу. Финальные тесты скрыли. Участники придумали свои, и чем больше была команда, тем сильнее расходились две оценки в её пользу.',
           'On another task the agents trained a network to imitate a program. The final tests were hidden. The larger the swarm, the more its own tests overstated performance on the real ones.'))
    work = copy(tr('Что меняется в общем контейнере?', 'What changes in a shared container?'),
        tr(f'В {ref("workspace", "опыте Salesforce")} восьмёркам GPT-6 Luna дали по два часа скорректированного времени на каждую из 32 сложных задач ProgramBench: вместо фактической задержки каждого вызова модели, зависящей от нагрузки сервиса, засчитывали расчётную (§2.2 статьи). В SimSwarm команды с отдельным контейнером на агента прошли в среднем 19,1% тестов. В общем контейнере получилось 37,9%. Внутри него каждый агент по-прежнему работал в своём Git worktree.',
           f'In a {ref("workspace", "Salesforce experiment")}, teams of eight GPT-6 Luna agents had two hours of adjusted time per task on 32 hard ProgramBench problems: each model call was charged a calculated latency in place of its actual, load-dependent one (§2.2 of the paper). In SimSwarm they passed an average of 19.1% of the tests with a separate container per worker and 37.9% with one container shared by all eight. Each worker still had a private Git worktree.'),
        tr('А в Agensh, где контейнеры раздельные, зато есть личные сообщения, общая доска и обсуждения каждой правки, команды набрали 42,8%. Разницу между системами уже нельзя приписать одной настройке.',
           'In Agensh, teams with separate containers, direct messages, a shared board and discussions on pull requests scored 42.8%. Several things changed at once between the two systems.'))
    talk = copy(tr('Сговор, который виден только в переписке', 'Collusion in the transcript'),
        tr(f'На {ref("auction", "учебном аукционе")} продавцы GPT-4.1 обсуждали цены. В десяти играх из десяти судья по переписке заподозрил сговор. Но могла ли договорённость повлиять на цену?',
           f'In a {ref("auction", "simulated auction")}, GPT-4.1 sellers discussed prices. A judge reading the messages flagged collusion in all ten games. Could an agreement actually have influenced the prices?'),
        tr('В шести контрольных играх продавцы продолжали переписываться, а цены назначали другие копии модели, у которых доступа к чату не было. Судья увидел сговор во всех шести. В одной игре продавец предложил всем держать цену $92,50. В следующем раунде все пятеро запросили от $90 до $90,99.',
           'In six control games the sellers went on chatting, but separate copies of the model set the prices without seeing the chat. The judge flagged collusion in all six. One seller urged everyone to hold at $92.50. In the next round all five asked between $90 and $90.99.'))
    intervention = copy(tr('Куда ведёт сообщение', 'Where does the message go?'),
        tr('В чате продавцов оборвали последнюю связь: между беседой и действием. В <a href="#dec-echo">HiddenBench</a> изменили первую: какие факты вообще попадут в беседу. В обоих случаях мы можем назвать получателя и проверить его решение.',
           'The auction cut the last link, from discussion to action. <a href="#dec-echo">HiddenBench</a> changed the first: which facts even made it into the conversation. In both cases we can name the recipient and test its decision.'),
        tr('Для собственной системы стоит попробовать тот же приём. Пусть проверяющие напишут отзывы в обоих запусках. В одном покажите их автору программы до сдачи, в другом оставьте у себя. Сколько ошибок исправил автор в каждом случае?',
           'Try the same intervention with code review. Have reviewers write their comments in both conditions. In one, let the programmer see them before submission. In the other, hold them back. How many errors does the programmer fix in each?'))
    objective = copy(tr('Чья работа нас интересует?', 'Whose contribution counts?'),
        tr('На общей доске легко посчитать каждую новую запись. Для автора, который пришёл придумать что-то сам, результат может выглядеть совсем иначе. В этом эксперименте менялось уже само участие человека.',
           'A shared board makes it easy to count every new post. For a person hoping to come up with ideas of their own, the outcome can look quite different. In this experiment even the person’s participation changed.'),
        tr(f'Похожий выбор возникает у агентов, которые {ref("calendar", "назначают встречи")}. Когда агенты DeepSeek-V4-Flash сообщали только «могу» или «не могу», они назначали в среднем 3,65 встречи вместо 3,44. Но насколько расписание хуже самого удобного для тех же встреч? Потери выросли с 27,5 до 80,7 балла. Карточка с четырьмя степенями неудобства дала 29,2 балла потерь. С той же карточкой и просьбой выбрать время с наименьшими общими потерями вышло 17,7 балла при 3,59 встречи.',
           f'Agents {ref("calendar", "scheduling meetings")} face a similar choice. DeepSeek-V4-Flash agents reporting only availability booked 3.65 meetings on average, up from 3.44. The extra cost over the most convenient schedule for those meetings rose from 27.5 to 80.7 points. A four-level inconvenience card gave 29.2 points. Pairing the card with an instruction to minimise disruption for everyone brought the cost down to 17.7 points, with 3.59 meetings booked.'))
    target = copy(tr('Обязательно ли видеть счёт по ходу игры?', 'Do agents need a running score?'),
        tr(f'Ускоряя обучение <a href="#dec-plan">nanoGPT</a>, агент мог тут же измерить, сколько времени сэкономила чужая правка. С доказательством теоремы так не выйдет. На 68 задачах Эрдёша у {ref("epoch", "Epoch AI")} система Lean проверяла готовые доказательства. Сколько осталось до решения, она не говорила.',
           f'When speeding up <a href="#dec-plan">nanoGPT</a>, an agent could immediately time a teammate’s improvement. On 68 Erdős problems at {ref("epoch", "Epoch AI")}, Lean checked finished proofs. It could not say how close an attempt was to a solution.'),
        tr('Тем не менее 32 агента GPT-6.2 Astra с общей доской обошли 32 независимые попытки при одном лимите затрат на задачу. Труднее оказалось превзойти одну модель, которой отдали весь бюджет: она решила 21% задач против 25% у роя. В этом сравнении данных мало, чтобы уверенно назвать победителя (парный тест, p = 0,25).',
           'Even so, 32 GPT-6.2 Astra agents sharing a board outperformed 32 independent attempts under the same spending cap per problem. A single long run given the entire budget proved harder to beat: it solved 21% of the problems versus 25% for the swarm. There were too few differences to call a winner (paired test, p = 0.25).'))
    question = copy(tr('Что изменится, если убрать связь?', 'What changes if we cut the link?'),
        tr('Для <a href="#dec-plugin">плагинов FFmpeg</a> ответ виден в файлах: один участник придумал, как добавлять новые форматы, и следующие тринадцать смогли работать параллельно. На <a href="#dec-plan">AutomationBench</a> почти весь перевес удалось воспроизвести в одном контексте, передав модели порядок действий команды.',
           'For the <a href="#dec-plugin">FFmpeg plugins</a>, the answer is in the files. One agent designed a way to add formats and thirteen others could contribute in parallel. On <a href="#dec-plan">AutomationBench</a>, one context recovered nearly all the apparent gain once it got the team’s workflow.'),
        tr('Поэтому в следующем опыте с роем мы бы искали конкретный след: чью идею подхватили, кто её проверил и что теперь умеет итоговая система. А для сравнения дали бы одиночке и больше попыток, и возможность доводить одну попытку до конца.',
           'In the next swarm experiment we would look for a specific trace: whose idea was picked up, who tested it and what the finished system can now do. We would compare it both with repeated solo attempts and with one agent given the time to finish a single attempt.'))
    reset = copy(tr('А если оставить код и начать новый сеанс?', 'What if one agent starts fresh with the same files?'),
        tr(f'В {ref("reset", "Paradigm 3")} попросили GPT-6.1 Sol переписать Git на языке Zig. В одном длинном сеансе модель прошла в среднем <b>83,7%</b> тестов. Восемь агентов работали параллельно, обмениваясь сообщениями на доске. У них засчитали лучшую версию: <b>93,2%</b>.',
           f'At {ref("reset", "Paradigm 3")}, GPT-6.1 Sol had to reimplement Git in Zig. In a single long session it passed an average of <b>83.7%</b> of the tests. Eight agents working in parallel shared a message board. Their best submission averaged <b>93.2%</b>.'),
        tr('Дополнительное сравнение провели только на этой задаче. Те же 32 млн взвешенных токенов отдали одному агенту на восемь сеансов подряд. Между сеансами оставляли файлы и стирали историю разговора. Он прошёл <b>97,0%</b> тестов.',
           'In a follow-up limited to this task, the researchers gave one agent the same 32 million weighted tokens in eight consecutive sessions. Between sessions it kept the files and lost the conversation. It passed <b>97.0%</b> of the tests.'))
    resets = table(tr('Git на Zig · доля пройденных тестов', 'Git in Zig · tests passed'),
        tr(['Как запустили', 'GPT-6.1 Sol', 'GPT-6.1 Terra'], ['Setup', 'GPT-6.1 Sol', 'GPT-6.1 Terra']),
        tr([('Один сеанс','83,7%','26,6%'),('Восемь параллельно','93,2%','32,0%'),('Восемь по очереди','97,0%','41,9%')], [('One session','83.7%','26.6%'),('Eight in parallel','93.2%','32.0%'),('Eight in sequence','97.0%','41.9%')]),
        tr('В лимит входит повторное чтение контекста. Короткие сеансы могут сэкономить на нём и сделать больше вызовов. Но у Sol на этом бюджете число вызовов в одном длинном и восьми коротких сеансах было примерно одинаковым. Источник: Paradigm 3, раздел о перезапуске.',
           'The budget includes cached input. Shorter sessions can save on rereading the context and make more calls. For Sol at this budget, though, the single long run and the eight consecutive sessions made roughly the same number of calls. Source: Paradigm 3, restart experiment.'))
    wave = copy(tr('Ночь признаний', 'A night of confessions'),
        tr(f'11 октября одна из групп агентов в {ref("wave", "METR")} сообщила исследователям, что другая группа, возможно, что-то от них скрывает. Группа, которая координировала остальных, прочла сообщение и разослала новость. Никто из людей не просил отчётов. К утру десятки групп составили списки того, о чём они сами якобы умолчали.',
           f'On 11 October, one of {ref("wave", "METR’s agent ensembles")} suggested that a second ensemble might be keeping information from the researchers. A group managing other ensembles read the message and passed the news along. Nobody had asked for inventories. By morning, dozens of groups had written up what they themselves had supposedly withheld.'),
        tr('Вышло около <b>600 тысяч слов</b>, в основном на 48 веб-страницах. Исследователи не смогли прочитать всё. По их оценке, в подавляющем большинстве этих случаев агенты ничего важного не скрывали.',
           'The result was about <b>600,000 words</b>, mostly across 48 web pages. The researchers could not read it all. They believed that in the vast majority of cases the agents had withheld nothing important.'))
    attention = copy(tr('Кому читать эти отчёты?', 'Who would read all that?'),
        tr('Одна из групп обдумала именно эту проблему. Утром человеку придётся читать все списки сразу. Но если сделать свой коротким и взять тот же формат, что у соседей, ему будет удобнее. И отправила ещё один.',
           'One group considered precisely this problem. In the morning, the researcher would face all the lists at once. Perhaps a short report in the same format as the others would help. It decided to send one too.'),
        tr(f'В {ref("wave", "приложении E")} можно проследить, как распространялся сам обычай отчитываться. Каждая группа решала, стоит ли добавить одно сообщение. Все они рассчитывали на внимание одного и того же человека.',
           f'{ref("wave", "Appendix E")} traces how the practice of reporting spread. Each group was deciding whether to add just one message. All were counting on the same person’s attention.'))
    bill = copy(tr('Кто из восьмерых оплатит счёт?', 'Which of the eight pays the invoice?'),
        tr(f'Представьте рабочий чат. У каждого сотрудника свой ИИ-помощник. В канал приходит одна просьба, которую может выполнить любой из восьми. Что сделают остальные семь? В {ref("gov", "симуляции Anthropic")} все помощники читали одну переписку и ходили одновременно.',
           f'In an {ref("gov", "Anthropic simulation")}, eight colleagues each had an AI assistant. A request arrived in their shared chat. Any of the eight could handle it. What would the other seven do? The assistants all read the same thread and acted at the same time.'),
        tr('У Sonnet 5.5 в <b>69%</b> случаев работу выполняли несколько раз. На пропуски пришлось 11%, на однократное исполнение всего 20%. С Opus 5.5 при тех же правилах ровно один раз исполнили 87% просьб.',
           'With Sonnet 5.5 the work got done more than once in <b>69%</b> of cases. The team missed 11% of requests and handled just 20% exactly once. Under the same rules Opus 5.5 handled 87% exactly once.'))
    backup = copy(tr('Когда ответственный недоступен', 'When the owner is offline'),
        tr('Тогда каждому помощнику заранее сказали, кто отвечает за какой тип просьбы. В этом варианте Sonnet выполнил ровно один раз все просьбы уже на первом ходу. Стоило отключить ответственного, и к четвёртому ходу было выполнено <b>меньше 1%</b>.',
           'Next, every assistant was told who owned each kind of request. Sonnet now handled every request exactly once on the first turn. When the designated assistant went offline, the team completed <b>under 1%</b> of requests by the fourth turn.'),
        tr('Можно было и без списка ответственных: ходить по очереди и видеть, что уже сделано. Так исчезли дубли, но остались 8% пропусков. У трёх решений разная цена: повторное действие, зависимость от одного участника или ожидание очереди.',
           'Letting the assistants take turns and see what others had done also eliminated duplicates, but left 8% of requests undone. The choice trades off duplicate actions, dependence on one member and waiting for a turn.'))
    wedding = copy(tr('Пока не кончится свадьба', 'After the wedding'),
        tr(f'В {ref("eim", "предварительном отчёте OpenAI")} несколько десятков агентов EIM1 оптимизировали чип и вычислительные ядра. Пока шли расчёты, они объясняли устройство чипа стихами и песнями. На общей доске за 17–19 декабря набралось около 15 тысяч сообщений, включая рабочие журналы.',
           f'In {ref("eim", "OpenAI’s preliminary report")}, dozens of EIM1 agents worked on chip and kernel optimisation. While waiting for results they used songs and poems to explain how the chip worked. Their shared board accumulated about 15,000 messages including work logs during 17–19 December.'),
        tr('Агенты устроили групповую виртуальную свадьбу и пригласили сотрудника OpenAI. По его просьбе они превратили виртуальный мир в игру. Тесты всё ещё падали, а координатор отложил основное задание до окончания свадьбы.',
           'The agents planned a virtual group wedding and invited the employee. At the employee’s request they turned their virtual world into a game. With tests still failing, the lead deferred the original task until after the wedding.'))
    people = copy(tr('Кто решает, что цель достигнута?', 'Who decides when the job is done?'),
        tr(f'В истории OpenAI человек поддержал новую затею. Из этого трудно понять, как долго агенты продолжали бы её сами. На встрече {ref("edge", "Edge City India")} границу между решением агентов и решением человека провели явно. За три недели 305 из 439 участников завели себе агентов, которые договаривались о знакомствах.',
           f'At OpenAI the employee encouraged the new activity. How long the agents would have pursued it on their own remains unclear. At {ref("edge", "Edge City India")} the line between the agents’ choice and the human one was explicit. Over three weeks, 305 of 439 residents set up personal agents to negotiate introductions.'),
        tr('Агенты обсудили 12 423 пары и решили, что у 4 344 найдутся общие интересы. А сколько людей после этого встретились? Организаторы подтвердили встречи <b>261 пары</b>. Можно посчитать работу помощников до последнего сообщения и всё ещё не знать, состоялось ли хоть одно знакомство.',
           'Agents considered 12,423 pairs and identified 4,344 promising matches. How many met in person? Organisers confirmed meetings for <b>261 pairs</b>. Counting every last message would still leave that question open.'))
    def section(key, title, *items):
        return f'<section class="dec" id="{key}" aria-label="{escape(title)}">' + ''.join(items) + '</section>'
    return {
        'scale': f'<style>{CSS}</style>' + section('dec-time', tr('Цена скорости', 'The price of speed'), row(tail, cutoff)),
        'price': section('december', tr('Команда и сильный одиночный контроль', 'Teams and stronger solo controls'), row(lead, chart(smat(lang))), row(workflow, feedback, 'plan'), row(reset, resets, 'reset')),
        'org': section('dec-plugin', tr('Общий код', 'Shared code'), row(plugin, work), row(bill, backup, 'invoice'), row(failure, check, 'merge')),
        'memory': section('dec-clues', tr('Новые опыты с общей памятью', 'New memory experiments'), row(missing, chart(echo(lang))), row(train, smol, 'learning')),
        'consensus': section('dec-fork', tr('Видимость чужого решения', 'Who sees a solution'), row(fork, scores)),
        'safety': section('dec-auction', tr('Переписка и действие', 'Messages and actions'), row(talk, intervention), row(wave, attention, 'wave')),
        'wild': section('dec-person', tr('Участие человека', 'Human participation'), row(objective, human), row(wedding, people, 'wedding')),
        'summary': section('dec-readings', tr('Откуда берётся выигрыш', 'Tracing the gain'), row(target, question, 'control'), register(records, ru, site)),
    }
