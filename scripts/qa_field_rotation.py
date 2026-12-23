#!/usr/bin/env python3
"""Rotate the actual Field page without navigating or scrolling after resize.

python scripts/qa_field_rotation.py OUT [--pages DIR] [--caption-only]
DIR contains Swarm-Field-{RU,EN}.html (default: delivery/). Fresh OUT retains
source hashes, measurements and screenshots, including failures. No network.
"""
import argparse
import hashlib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
GEOM = """() => {
 const h=document.getElementById('s0'), cap=document.getElementById('hCap'), a=document.getElementById('hA');
 const r=cap.getBoundingClientRect(), tabs=cap.querySelector('.tabs').getBoundingClientRect(), c=getComputedStyle(cap);
 // The first piece of the entry's text that begins under the header: what a reader sees at the top of the window.
 const lo=document.querySelector('.top').offsetHeight;
 const read=[...document.querySelectorAll('.intro :is(h1,p,li)')].find(e=>{const b=e.getBoundingClientRect(); return b.height && b.top>lo-4;});
 const top=h.getBoundingClientRect().top+scrollY, ex=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--hx'))||0;
 return {y:scrollY,top,ex,reading:read ? read.textContent.trim().slice(0,48) : null,height:innerHeight,
   phase:(scrollY-top-ex)/document.querySelector('.pin').offsetHeight,   // in heights of the pinned first screen: a browser's bar does not change them
   fraction:ex ? (scrollY-top)/ex : 0, capOpacity:+c.opacity,visibility:c.visibility,pointer:c.pointerEvents,
   capBottom:r.bottom,tabsTop:tabs.top,tabsBottom:tabs.bottom,asideOpacity:+getComputedStyle(a).opacity,
   selected:[...cap.querySelectorAll('.tab')].findIndex(t=>t.getAttribute('aria-selected')==='true'),
   overflow:document.documentElement.scrollWidth>innerWidth+1};
}"""


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('out',type=Path)
    ap.add_argument('--pages',type=Path,default=ROOT/'delivery')
    ap.add_argument('--caption-only',action='store_true')
    args=ap.parse_args(); args.out.mkdir(parents=True,exist_ok=False)
    rows=[]
    def record(row):
        rows.append(row)
        with (args.out/'checks.jsonl').open('a') as f:
            f.write(json.dumps(row,ensure_ascii=False)+'\n')
        print(('PASS ' if row['ok'] else 'FAIL ')+row['name'],flush=True)
    sources={lang:(args.pages/f'Swarm-Field-{lang.upper()}.html').resolve() for lang in ('ru','en')}
    (args.out/'sources.json').write_text(json.dumps({lang:{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for lang,p in sources.items()},indent=2))
    with sync_playwright() as pw:
        for engine in ('chromium','webkit'):
            browser=getattr(pw,engine).launch()
            try:
                for lang,path in sources.items():
                    for reduced in ((False,) if args.caption_only else (False,True)):
                        for state in (('caption',) if args.caption_only else ('intro','start','sheet','caption','aside','zoom')):
                            name=f'{engine}-{lang}-{"reduced" if reduced else "motion"}-{state}'
                            with browser.new_context(viewport={'width':393,'height':659},has_touch=True,
                                    reduced_motion='reduce' if reduced else 'no-preference') as ctx:
                                errors=[]
                                ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(('file:','data:','about:')) else (errors.append(r.request.url),r.abort()))
                                pg=ctx.new_page(); pg.on('pageerror',lambda e:errors.append(str(e)))
                                pg.goto(path.as_uri()); pg.wait_for_timeout(400)
                                g=pg.evaluate(GEOM)
                                target={'intro':120,'start':g['top'],'sheet':g['top']+g['ex']*.5,
                                        'caption':g['top']+g['ex'],'aside':g['top']+g['ex']+g['height'],
                                        'zoom':g['top']+g['ex']+2*g['height']}[state]
                                # A reader scrolls through the introduction until the caption is fully shown.
                                pg.mouse.wheel(0,target); pg.wait_for_timeout(500)
                                first=pg.evaluate(GEOM); pg.screenshot(path=str(args.out/(name+'-before.png')))
                                seq=[]; ok=True
                                for label,w,h in (('landscape',734,343),('portrait',393,659),('bar-hidden',393,743),('bar-shown',393,659)):
                                    pg.set_viewport_size({'width':w,'height':h})
                                    pg.wait_for_timeout(500)
                                    r=pg.evaluate(GEOM); seq.append(dict(view=label,**r))
                                    # No scrollTo, focus, click, reload or navigation between resize and assertions.
                                    if state=='intro':       # the same text stays under the header; the same window, the same place
                                        good=r['y']<r['top'] and r['reading']==first['reading'] and (w!=393 or abs(r['y']-first['y'])<2)
                                    elif state in ('start','sheet','caption'):
                                        want={'start':0,'sheet':first['fraction'],'caption':1}[state]
                                        good=(abs(r['y']-r['top']-want*r['ex'])<2 and r['capOpacity']>.99
                                              and r['visibility']=='visible' and r['pointer']!='none')
                                        if state=='caption':
                                            good=good and r['tabsTop']>=0 and r['tabsBottom']<=h and r['capBottom']<=h+1
                                    else:
                                        good=abs(r['phase']-first['phase'])<.01
                                        if state=='aside': good=good and r['asideOpacity']>.99
                                    ok=ok and good and not r['overflow']
                                    if label in ('landscape','portrait'):
                                        pg.screenshot(path=str(args.out/(name+'-'+label+'.png')))
                                # After recording the entire untouched rotation, prove that the tabs still work.
                                keyboard=None
                                if state=='caption' and ok:
                                    pg.locator('.tab').first.click(); pg.locator('.tab').first.press('ArrowRight'); pg.wait_for_timeout(100)
                                    keyboard=pg.evaluate(GEOM)['selected']==1
                                    ok=ok and keyboard
                                record(dict(name=name,ok=ok and not errors,first=first,rotations=seq,keyboard=keyboard,errors=errors))
            finally:
                browser.close()
    (args.out/'summary.json').write_text(json.dumps(dict(total=len(rows),passed=sum(r['ok'] for r in rows)),indent=2))
    raise SystemExit(0 if all(r['ok'] for r in rows) else 1)


if __name__=='__main__': main()
