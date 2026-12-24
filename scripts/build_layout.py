#!/usr/bin/env python3
"""Build self-contained original static site, clickable app, HTML deck, infographic or poster."""
import argparse,base64,html,json,math,mimetypes,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TOKENS=json.loads((ROOT/'assets/design-tokens.json').read_text())
CSS=(ROOT/'assets/templates/comic-theme.css').read_text()
E=lambda x:html.escape(str(x),quote=True)

def text(v,k,optional=False):
    x=v.get(k,'')
    if not isinstance(x,str) or (not optional and not x.strip()):raise ValueError(f"{k} requires nonempty text")
    return x.strip()
def seq(v,k,minn=1,maxn=24):
    x=v.get(k)
    if not isinstance(x,list) or not minn<=len(x)<=maxn or not all(isinstance(i,dict) for i in x):raise ValueError(f"{k} needs {minn}–{maxn} objects")
    return x
def image(v,root,cls=""):
    path=text(v,'image',True)
    if not path:return ''
    alt=text(v,'alt')
    p=(root/path).resolve()
    if not p.is_relative_to(root.resolve()) or not p.is_file():raise ValueError("image must be a local existing file within spec directory")
    if p.name=='reference-board.jpg':raise ValueError("private analysis board cannot be output artwork")
    mime=mimetypes.guess_type(p)[0]
    if mime not in ('image/jpeg','image/png','image/webp','image/gif','image/avif'):raise ValueError("Unsupported image type")
    if p.stat().st_size>12_000_000:raise ValueError("image exceeds 12 MB; use appropriately sized artwork")
    return f'<img class="{E(cls)}" src="data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}" alt="{E(alt)}">'
def panel(v,root):
    im=image(v,root)
    return '<article class="panel">'+(f'<div class="panel-art">{im}</div>' if im else '')+f'<h3>{E(text(v,"title"))}</h3><p>{E(text(v,"body"))}</p></article>'
def rows(v):
    items=seq(v,'data',1,14)
    unit=text(v,'unit')
    seen=set();out=[]
    for i in items:
        label=text(i,'label');n=i.get('value')
        if label in seen:raise ValueError("duplicate data label")
        if isinstance(n,bool) or not isinstance(n,(int,float)) or not math.isfinite(n) or n<0:raise ValueError("bar values must be finite and non-negative")
        seen.add(label);out.append((label,n))
    return out,unit
def bars(v,table=False):
    items,unit=rows(v);maxv=max(1,*[n for _,n in items])
    out='<div class="chart-list" aria-label="Bar chart">'
    for lab,n in items:
        out+=f'<div class="bar-row"><span class="bar-label">{E(lab)}</span><div class="track" aria-hidden="true"><div class="fill" style="width:{n/maxv*100:.4f}%"></div></div><span class="bar-value">{E(format(n,"g"))} {E(unit)}</span></div>'
    out+='</div>'
    if table:out+='<table class="data-table"><thead><tr><th scope="col">Category</th><th scope="col">'+E(unit)+'</th></tr></thead><tbody>'+''.join(f'<tr><th scope="row">{E(l)}</th><td>{E(format(n,"g"))}</td></tr>' for l,n in items)+'</tbody></table>'
    return out
def compile_layout(v,root):
    if not isinstance(v,dict):raise ValueError("spec must be object")
    title=text(v,'title');kind=text(v,'kind');variant=text(v,'variant')
    if variant not in TOKENS['variants']:raise ValueError("unknown variant")
    palette=TOKENS['variants'][variant]
    vars=':root{'+''.join(f'--{k.replace("_","-")}:{val};' for k,val in palette.items())+''.join(f'--{k}:{val};' for k,val in TOKENS['typography'].items())+'--small:6px}'
    js=''
    if kind=='web':
        name=text(v,'brand');desc=text(v,'description');cta=text(v,'cta')
        sections=seq(v,'sections',1,8)
        nav=''.join(f'<a href="#section-{i}">{E(text(s,"title"))}</a>' for i,s in enumerate(sections))
        im=image(v,root)
        b=f'<header class="site-header"><div class="shell"><a class="brand" href="#top">{E(name)}</a><nav aria-label="Main navigation">{nav}</nav></div></header><main id="top" class="shell"><section class="hero"><div class="hero-copy"><h1>{E(title)}</h1><p>{E(desc)}</p><a class="cta" href="#section-0">{E(cta)}</a></div>'+ (f'<div class="hero-art">{im}</div>' if im else '')+'</section>'
        for i,s in enumerate(sections):b+=f'<section class="section ink-rule" id="section-{i}"><h2>{E(text(s,"title"))}</h2><div class="panel-grid">'+''.join(panel(x,root) for x in seq(s,'items',1,8))+'</div></section>'
        b+=f'</main><footer><div class="shell">{E(name)}</div></footer>'
    elif kind=='app':
        screens=seq(v,'screens',2,5);b=f'<main class="app-shell"><header class="app-head"><strong>{E(title)}</strong></header>'
        for i,s in enumerate(screens):
            b+=f'<section class="app-view" role="tabpanel" id="view-{i}" aria-labelledby="tab-{i}" '+('hidden' if i else '')+f'><h1>{E(text(s,"title"))}</h1><p class="muted">{E(text(s,"body"))}</p>'
            for entry in seq(s,'items',0,8):b+=panel(entry,root)
            b+='</section>'
        b+='<nav class="app-nav" role="tablist" aria-label="Screens">'+''.join(f'<button type="button" role="tab" id="tab-{i}" aria-controls="view-{i}" aria-selected="{str(i==0).lower()}" tabindex="{0 if i==0 else -1}">{E(text(s,"tab"))}</button>' for i,s in enumerate(screens))+'</nav></main>'
        js="""const tabs=[...document.querySelectorAll('[role=tab]')];function activate(i){tabs.forEach((t,j)=>{t.setAttribute('aria-selected',String(i===j));t.tabIndex=i===j?0:-1;document.getElementById(t.getAttribute('aria-controls')).hidden=i!==j;});}tabs.forEach((t,i)=>{t.addEventListener('click',()=>activate(i));t.addEventListener('keydown',e=>{if(['ArrowLeft','ArrowRight','Home','End'].includes(e.key)){e.preventDefault();let j=e.key==='Home'?0:e.key==='End'?tabs.length-1:(i+(e.key==='ArrowRight'?1:-1)+tabs.length)%tabs.length;activate(j);tabs[j].focus();}});});"""
    elif kind=='deck':
        slides=seq(v,'slides',1,20);b='<main class="slide-shell">'
        for i,s in enumerate(slides):
            st=text(s,'title');sub=text(s,'subtitle',True);layout=text(s,'layout')
            if layout=='cover':
                if i!=0:raise ValueError("cover must be first")
                im=image(s,root)
                b+=f'<section class="slide slide-cover {"with-art" if im else ""}"><div class="cover-copy"><h1>{E(st)}</h1>'+ (f'<p>{E(sub)}</p>' if sub else '')+'</div>'+im+'</section>'
            elif layout in ('bullets','bars'):
                b+=f'<section class="slide"><h2>{E(st)}</h2>'+ (f'<p class="slide-subtitle">{E(sub)}</p>' if sub else '')+'<div class="slide-content">'
                if layout=='bars':b+=bars(s)
                else:
                    points=s.get('points')
                    if not isinstance(points,list) or not 1<=len(points)<=5 or not all(isinstance(x,str) and x.strip() for x in points):raise ValueError("bullets require 1–5 texts")
                    b+='<ul>'+''.join(f'<li>{E(x)}</li>' for x in points)+'</ul>'
                b+='</div>'+ (f'<div class="slide-caption">{E(text(s,"source"))}</div>' if layout=='bars' else '')+'</section>'
            else:raise ValueError("unsupported slide layout")
        b+='</main>'
    elif kind=='infographic':
        b=f'<main class="infographic"><h1>{E(title)}</h1><p>{E(text(v,"description"))}</p>'+bars(v,True)+f'<p class="source">{E(text(v,"source"))}</p></main>'
    elif kind=='poster':
        im=image(v,root)
        if not im:raise ValueError("poster requires original approved illustration")
        b=f'<main class="poster"><h1>{E(title)}</h1><div class="poster-art">{im}</div><p>{E(text(v,"description"))}</p></main>'
    else:raise ValueError("unsupported kind")
    lang=text(v,'lang',True) or 'en'
    if not re.fullmatch(r'[A-Za-z0-9-]{2,15}',lang):raise ValueError("invalid lang")
    return f'<!doctype html><html lang="{E(lang)}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{E(title)}</title><style>{vars}{CSS}</style></head><body data-kind="{E(kind)}" data-variant="{E(variant)}">{b}<script>{js}</script></body></html>'
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('spec',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    try: rendered=compile_layout(json.loads(a.spec.read_text()),a.spec.resolve().parent)
    except (ValueError,OSError) as exc:p.error(str(exc))
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(rendered,encoding='utf-8');print(a.out)
if __name__=='__main__':main()
