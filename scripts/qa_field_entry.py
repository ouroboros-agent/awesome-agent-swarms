#!/usr/bin/env python3
"""Consumer checks for the research entry and its seam with the Field animation.
Run with an unused output directory; browsers and Python dependencies must already exist.
Opens the actual standalone files alone over file://, then tests the site language links.
A second argument --built=DIR takes the files from DIR/delivery and DIR/site (qa_field.py reads the same argument).
"""
import json
import shutil
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
import qa_field as Q

OUT = Path(sys.argv[1]).resolve()
BUILT = Path(Q.BUILT)
SIZES = [(1100, 750), (393, 659), (844, 390)]
GEOM = """() => {const h=document.getElementById('s0'); return {top:h.getBoundingClientRect().top+scrollY,
 ex:parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--hx'))||0,
 width:innerWidth,height:innerHeight,y:scrollY,overflow:document.documentElement.scrollWidth>innerWidth+1};}"""
ACTIVE = "(document.querySelector('.step.on')||{}).id"
SELECTED = "[...document.querySelectorAll('.tab')].findIndex(e=>e.getAttribute('aria-selected')==='true')"
ROWS = []

def check(name, good, data=None):
    row = dict(check=name, ok=bool(good), detail=data)
    ROWS.append(row)
    with (OUT/'checks.jsonl').open('a') as f:
        f.write(json.dumps(row, ensure_ascii=False)+'\n')
    print(('PASS ' if good else 'FAIL ')+name, flush=True)

def shot(pg, name):
    pg.screenshot(path=str(OUT/(name+'.png')))

def go(pg, y):
    pg.evaluate('(y)=>scrollTo(0,y)', y)
    pg.wait_for_timeout(450)

def press_tab(pg, mode):
    """As a reader does: the page is scrolled until the switch is in the window (on a phone the row of switches too, sideways),
    then the switch is pressed."""
    pg.locator('.tab').nth(mode).evaluate("e => { const t = e.parentElement; t.scrollLeft += e.getBoundingClientRect().left - t.getBoundingClientRect().left - 16; }")
    for _ in range(40):
        x, top, bottom, height = pg.locator('.tab').nth(mode).evaluate("e => { const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top, r.bottom, innerHeight]; }")
        if bottom <= height - 8: break
        pg.mouse.wheel(0, 40)
        pg.wait_for_timeout(120)
    pg.mouse.click(x, (top + bottom) / 2)

def run():
    OUT.mkdir(parents=True, exist_ok=False)
    paths={}
    for lang in ('ru','en'):
        d=OUT/'isolated'/lang;d.mkdir(parents=True)
        p=d/f'Swarm-Field-{lang.upper()}.html'
        shutil.copyfile(BUILT/'delivery'/p.name,p);paths[lang]=p
    with sync_playwright() as pw:
        for engine in ('chromium','webkit'):
            browser=getattr(pw,engine).launch()
            try:
                for lang in ('ru','en'):
                    for w,h in SIZES:
                        name=f'{engine}-{lang}-{w}x{h}'
                        opts=dict(viewport={'width':w,'height':h},device_scale_factor=1,has_touch=w!=1100)
                        with browser.new_context(**opts) as ctx:
                            errors=[];network=[]
                            ctx.route('**/*',lambda r:(network.append(r.request.url),r.abort()) if not r.request.url.startswith(('file:','data:','about:')) else r.continue_())
                            pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)))
                            pg.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
                            pg.goto(paths[lang].as_uri());pg.wait_for_timeout(500)
                            g=pg.evaluate(GEOM);shot(pg,name+'-intro')
                            # Canvas must be transparent over every visible pixel of the entry.
                            clear=pg.evaluate("""() => {const c=document.getElementById('field'), top=document.getElementById('s0').getBoundingClientRect().top,
                            d=c.getContext('2d').getImageData(0,0,c.width,Math.max(1,Math.min(c.height,Math.floor(top*c.height/innerHeight)))).data;
                            for(let i=3;i<d.length;i+=4)if(d[i])return false;return true;}""")
                            check(name+' actual viewport, H1, unclipped entry, clear canvas',g['width']==w and g['height']==h and not g['overflow'] and pg.locator('h1').count()==1 and clear,g)
                            if w==1100:
                                pg.wait_for_timeout(8000)
                                check(name+' stays on mode 1 while reading intro',pg.evaluate(SELECTED)==0)
                            # Normal scroll: the drawing enters with the hero, then pins.
                            go(pg,max(0,g['top']-h/2));shot(pg,name+'-seam')
                            go(pg,g['top']);shot(pg,name+'-hero')
                            if w==1100:
                                pg.wait_for_timeout(8000)
                                check(name+' automatic mode starts at hero',pg.evaluate(SELECTED)==1)
                            for mode in range(4):
                                go(pg,g['top'])
                                press_tab(pg,mode);pg.wait_for_timeout(650)
                                i=pg.locator('.tab').nth(mode).evaluate(Q.FOCUS_INFO)
                                check(name+f' mode {mode+1} usable',pg.evaluate(SELECTED)==mode and i['inside'] and i['hit'],i)
                                go(pg,g['top']+g['ex']);shot(pg,name+f'-mode{mode+1}')
                            # Keyboard enters through real intro links and reaches the scheme controls.
                            pg.goto(paths[lang].as_uri());pg.wait_for_timeout(500)
                            stops=[]
                            for _ in range(24):       # the header, the entry's links and its schemes come first
                                pg.keyboard.press(Q.NEXT_KEY(engine));pg.wait_for_timeout(250)
                                info=Q.focus_info(pg);stops.append(info)
                                if pg.evaluate("document.activeElement.classList.contains('tab')"):
                                    break
                            pg.keyboard.press('ArrowRight');pg.wait_for_timeout(250)
                            check(name+' keyboard through intro to scheme, arrow changes mode',all(Q.STOP_OK(i) for i in stops) and pg.evaluate(SELECTED)==1,stops)
                            for fragment in ('s0','s0-1','s3-6','s4-3','s5-4','s5-5','s6-0','s7-0'):
                                pg.goto(paths[lang].as_uri()+'#'+fragment);pg.wait_for_timeout(750)
                                active=pg.evaluate(ACTIVE)
                                if fragment=='s0':
                                    valid=abs(pg.evaluate(GEOM)['y']-pg.evaluate(GEOM)['top'])<2
                                elif fragment=='s0-1':
                                    valid=pg.locator('#hA').evaluate("e=>+getComputedStyle(e).opacity>.9")
                                else:
                                    valid=active==fragment
                                check(name+' deep #'+fragment,valid,{'active':active,'geom':pg.evaluate(GEOM)})
                                if fragment in ('s3-6','s4-3','s5-5','s6-0'):shot(pg,name+'-'+fragment)
                            check(name+' console and offline requests',not errors and not network,{'errors':errors,'network':network})
                        for js,rm,label in [(False,False,'nojs'),(True,True,'reduced')]:
                            with browser.new_context(**opts,java_script_enabled=js,reduced_motion='reduce' if rm else 'no-preference') as ctx:
                                pg=ctx.new_page();pg.goto(paths[lang].as_uri());pg.wait_for_timeout(400)
                                if js:
                                    go(pg,pg.evaluate(GEOM)['top']);pg.evaluate(Q.COUNT_RAF);a=pg.locator('#field').evaluate('c=>c.toDataURL()');pg.wait_for_timeout(500)
                                    check(name+' reduced motion static hero',pg.evaluate('__raf')==0 and a==pg.locator('#field').evaluate('c=>c.toDataURL()'))
                                else:
                                    text=pg.locator('body').inner_text()
                                    check(name+' noJS all scenes and four modes',pg.locator('.mode:visible').count()==4 and pg.locator('.step:visible').count()==36 and pg.locator('#field').evaluate("e=>getComputedStyle(e).display")=='none' and not pg.evaluate(GEOM)['overflow'] and len(text)>10000)
                                shot(pg,name+'-'+label)
                        # Site layout: no hash in intro, exact scene at each language switch.
                        with browser.new_context(**opts) as ctx:
                            pg=ctx.new_page()
                            for fragment in ('','s0','s0-1','s3-6','s5-4'):
                                pg.goto((BUILT/'site'/lang/'index.html').as_uri()+('#'+fragment if fragment else ''));pg.wait_for_timeout(650)
                                href=pg.locator('#lang').get_attribute('href');pg.locator('#lang').click();pg.wait_for_load_state();pg.wait_for_timeout(650)
                                actual=pg.evaluate('location.hash');active=pg.evaluate(ACTIVE)
                                valid=actual==('#'+fragment if fragment else '') and (not fragment or fragment.startswith('s0') or active==fragment)
                                if not fragment:valid=valid and pg.evaluate('scrollY')==0 and '#' not in href
                                if fragment=='s0-1':valid=valid and pg.locator('#hA').evaluate('e=>+getComputedStyle(e).opacity>.9')
                                check(name+' language at '+(fragment or 'intro'),valid,{'href':href,'hash':actual,'active':active})
                check(engine+' version',True,browser.version)
            finally:browser.close()
    (OUT/'results.json').write_text(json.dumps(ROWS,ensure_ascii=False,indent=2))
    raise SystemExit(int(any(not r['ok'] for r in ROWS)))

if __name__=='__main__':run()
