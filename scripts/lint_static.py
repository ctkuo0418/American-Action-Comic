#!/usr/bin/env python3
"""Static output integrity checks, independent of actual browser visual QA."""
import argparse,json,sys
from pathlib import Path
from html.parser import HTMLParser
from collections import Counter
from audit_layout import contrast
from build_layout import TOKENS
class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.ids=[];self.links=[];self.controls=[];self.images=[];self.kind=None;self.variant=None;self.titles=0;self.scripts=[];self.in_script=False;self.panels=[];self.tabs=[];self.slide_count=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if tag=='body':self.kind=a.get('data-kind');self.variant=a.get('data-variant')
        if tag=='title':self.titles+=1
        if tag=='a' and a.get('href','').startswith('#'):self.links.append(a['href'][1:])
        if tag=='img':self.images.append(a)
        if 'aria-controls' in a:self.controls.append(a['aria-controls'])
        if a.get('role')=='tabpanel':self.panels.append(a)
        if a.get('role')=='tab':self.tabs.append(a)
        if 'slide' in a.get('class','').split():self.slide_count+=1
        if tag=='script':self.in_script=True
    def handle_endtag(self,tag):
        if tag=='script':self.in_script=False
    def handle_data(self,data):
        if self.in_script:self.scripts.append(data)
def lint(source):
    p=Parser();p.feed(source);issues=[]
    for i,n in Counter(p.ids).items():
        if n>1:issues.append('duplicate id '+i)
    for x in p.links+p.controls:
        if x not in p.ids:issues.append('missing local target '+x)
    for a in p.images:
        if not a.get('alt','').strip():issues.append('missing alt text')
        if not a.get('src','').startswith('data:image/'):issues.append('image not embedded')
    if p.titles!=1:issues.append('expected one document title')
    if p.kind=='app':
        if sum(x.get('aria-selected')=='true' for x in p.tabs)!=1:issues.append('not exactly one selected tab')
        if sum('hidden' not in x for x in p.panels)!=1:issues.append('not exactly one initial panel')
        if len(p.panels)!=len(p.tabs):issues.append('tab/panel count mismatch')
    if p.kind=='deck' and not p.slide_count:issues.append('no slides')
    t=TOKENS['variants'].get(p.variant)
    if t:
        for a,b in [('text','canvas'),('text','surface'),('muted','canvas'),('muted','surface'),('on_accent','accent')]:
            if contrast(t[a],t[b])<4.5:issues.append('low token contrast '+a+'/'+b)
    else:issues.append('unknown variant')
    return {'pass':not issues,'issues':issues,'kind':p.kind,'slides':p.slide_count,'images':len(p.images),'tabs':len(p.tabs),'note':'Static checks only; browser rendering/interactions not verified.'},p
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('file',type=Path);a.add_argument('--out',type=Path,required=True);o=a.parse_args();r,_=lint(o.file.read_text());o.out.parent.mkdir(parents=True,exist_ok=True);o.out.write_text(json.dumps(r,indent=2));print(json.dumps(r));sys.exit(0 if r['pass'] else 1)
if __name__=='__main__':main()
