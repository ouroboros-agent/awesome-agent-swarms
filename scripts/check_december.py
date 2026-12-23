"""Check the search ledger, the dated reading list and what readers can open."""
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'updates' / '2026-12-22'


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = Counter()
        self.links = []
        self.feed(path.read_text(encoding='utf-8'))
        self.close()

    def handle_starttag(self, tag, attrs):
        row = dict(attrs)
        if 'id' in row:
            self.ids[row['id']] += 1
        if tag == 'a' and 'href' in row:
            self.links.append(row['href'])


def check():
    records = json.loads((HERE / 'evidence.json').read_text(encoding='utf-8'))
    search = json.loads((HERE / 'search.json').read_text(encoding='utf-8'))
    papers = [a for q in search['arxiv']['by_query'] for a in q['ids']]
    stories = [a for items in search['hn']['by_query'].values() for a in items]
    assert (len(papers), len(set(a.split('v')[0] for a in papers))) == (1342, 1076)
    assert (len(stories), len(set(stories))) == (961, 571)
    assert len(search['openalex_top_100']) == 100
    assert len(records) == len({a['url'] for a in records}) == len({a['id'] for a in records})
    for a in records:
        assert all(a.get(f) for f in ('en','ru','locator','kind','url','id','date','authors','title'))
        assert urlsplit(a['url']).scheme == 'https'
        if a['kind'] == 'preprint':
            assert len(bytes.fromhex(a['pdf_sha256'])) == 32 and a['url'].endswith(a['version'])
    anchors = {'dec-source-' + a['id'] for a in records}
    urls = {a['url'] for a in records}
    for lang in ('en','ru'):
        paths = [ROOT / 'site' / lang / 'index.html', ROOT / 'delivery' / ('Swarm-Field-' + lang.upper() + '.html')]
        if lang == 'en':
            paths.append(ROOT / 'site' / 'index.html')
        for path in paths:
            page = Page(path)
            assert not [k for k,n in page.ids.items() if n != 1], path
            assert page.ids['s0'] == 1
            ids = list(page.ids)
            for start, inset, end in [('s0','dec-time','s2'), ('r-price','december','s3'), ('r-org','dec-plugin','s4'), ('r-memory','dec-echo','r-consensus'), ('r-consensus','dec-fork','s5'), ('r-safety','dec-auction','r-wild'), ('r-wild','dec-person','r-summary'), ('r-summary','dec-register','s6')]:
                assert ids.index(start) < ids.index(inset) < ids.index(end), (path,inset)
            actual = {k for k in page.ids if k.startswith('dec-source-')}
            assert anchors == actual, (path, anchors ^ actual)
            assert all(page.ids[k] == 1 for k in anchors | {'december','dec-register','dec-smat','dec-echo','dec-fork','dec-learning','dec-merge','dec-time','dec-wave','dec-reset','dec-invoice','dec-wedding'})
            assert not urls - set(page.links), (path, urls - set(page.links))
            resources = {s for s in page.links if 'data/2026-12-22/' in s}
            assert len(resources) == (0 if path.parent.name == 'delivery' else 5), path
            for s in resources:
                assert (path.parent / s).read_bytes() == (HERE / s.split('data/2026-12-22/')[1]).read_bytes(), s
            assert all(page.ids[x[1:]] == 1 for x in page.links if x.startswith('#dec'))
            print(path.relative_to(ROOT), '·', len(actual), 'December readings')


if __name__ == '__main__':
    check()
