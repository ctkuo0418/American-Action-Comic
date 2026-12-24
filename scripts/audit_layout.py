#!/usr/bin/env python3
"""Local browser QA: responsive overflow, broken images/links, token contrast, app interaction, print PDF."""
import argparse,json,shutil,sys
from pathlib import Path

def luminance(s):
    rgb=[int(s[i:i+2],16)/255 for i in (1,3,5)]
    return sum(a*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for a,v in zip((.2126,.7152,.0722),rgb))
def contrast(a,b):
    l=sorted([luminance(a),luminance(b)]);return (l[1]+.05)/(l[0]+.05)
def audit(path,out,*,pdf=False,browser_path=None):
    from playwright.sync_api import sync_playwright, Error as PlaywrightError
    out.mkdir(parents=True,exist_ok=True); errors=[]; checks=[]
    with sync_playwright() as p:
        exe=browser_path or shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome')
        try: browser=p.chromium.launch(executable_path=exe,headless=True)
        except PlaywrightError as exc: raise ValueError('Chromium unavailable; real browser QA not run. Check installed browser or --browser.') from exc
        page=browser.new_page(viewport={'width':1280,'height':900})
        page.on('pageerror',lambda exc:errors.append('page error: '+str(exc)))
        page.on('console',lambda msg:errors.append('console error: '+msg.text) if msg.type=='error' else None)
        page.goto(path.resolve().as_uri(),wait_until='load')
        kind=page.locator('body').get_attribute('data-kind')
        if not page.title():errors.append('missing title')
        palette=page.evaluate("""()=>{const s=getComputedStyle(document.documentElement);return Object.fromEntries(['text','muted','canvas','surface','accent','on-accent','secondary'].map(k=>[k,s.getPropertyValue('--'+k).trim()]))}""")
        for a,b in [('text','canvas'),('text','surface'),('muted','canvas'),('muted','surface'),('on-accent','accent')]:
            try: ratio=contrast(palette[a],palette[b])
            except (ValueError,IndexError):errors.append(f'invalid contrast tokens: {a}/{b}');continue
            checks.append({'contrast':f'{a}/{b}','ratio':round(ratio,2)})
            if ratio<4.5:errors.append(f'contrast below 4.5:1: {a}/{b} ({ratio:.2f})')
        sizes=[(1280,900),(768,1024),(390,844)] if kind!='deck' else [(1280,720)]
        for w,h in sizes:
            page.set_viewport_size({'width':w,'height':h})
            # Wait for fonts and renders without network.
            page.evaluate('document.fonts.ready')
            result=page.evaluate("""()=>({overflow:document.documentElement.scrollWidth>innerWidth+1,broken:[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.alt),missingAlt:[...document.images].filter(i=>!i.hasAttribute('alt')).length,missingAnchors:[...document.querySelectorAll('a[href^="#"]')].filter(a=>!document.getElementById(a.hash.slice(1))).map(a=>a.hash),unnamed:[...document.querySelectorAll('button,a')].filter(e=>!e.textContent.trim()&&!e.getAttribute('aria-label')).length,slides:[...document.querySelectorAll('.slide')].map(e=>({overflow:e.scrollHeight>e.clientHeight+1||e.scrollWidth>e.clientWidth+1}))})""")
            checks.append({'viewport':[w,h],**result})
            if result['overflow'] or result['broken'] or result['missingAlt'] or result['missingAnchors'] or result['unnamed'] or any(x['overflow'] for x in result['slides']):errors.append(f'layout integrity failure at {w}: {result}')
            if kind=='app':
                tabs=page.get_by_role('tab')
                for i in range(tabs.count()):
                    tabs.nth(i).click()
                    if tabs.nth(i).get_attribute('aria-selected')!='true' or page.get_by_role('tabpanel').count()!=1:errors.append(f'app tab failed at {w}: {i}')
                    page.screenshot(path=str(out/f'app-{w}-screen-{i+1}.png'),full_page=True)
                tabs.first.click();tabs.first.focus();tabs.first.press('ArrowRight')
                if tabs.nth(1).get_attribute('aria-selected')!='true':errors.append('app keyboard navigation failed')
                tabs.first.click()
            if kind=='deck':
                for i,slide in enumerate(page.locator('.slide').all(),1):slide.screenshot(path=str(out/f'slide-{i:02d}.png'))
            else:page.screenshot(path=str(out/f'preview-{w}.png'),full_page=True)
        if pdf:
            if kind!='deck':raise ValueError('--pdf applies to deck only')
            page.pdf(path=str(out/'deck.pdf'),print_background=True,prefer_css_page_size=True)
        browser.close()
    result={'kind':kind,'checks':checks,'errors':errors,'pass':not errors,
            'limitations':'Automated diagnostics; inspect rendered screenshots for crop, aesthetics, spacing and factual accuracy.'}
    (out/'audit.json').write_text(json.dumps(result,indent=2));return result
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('html',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--pdf',action='store_true');p.add_argument('--browser');a=p.parse_args()
    try:r=audit(a.html,a.out,pdf=a.pdf,browser_path=a.browser)
    except (ImportError,OSError,ValueError) as e:p.error(str(e))
    print(json.dumps({'pass':r['pass'],'errors':r['errors']},indent=2));sys.exit(0 if r['pass'] else 1)
if __name__=='__main__':main()
