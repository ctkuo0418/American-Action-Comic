#!/usr/bin/env python3
"""Validate six candidate cards and selected three differ in core mechanisms, not just hue."""
import argparse,json,sys
from pathlib import Path
FIELDS=('id','method','concept','composition','typography','lighting','palette','asset_strategy')
METHODS={'expert','reference','variant'}
def check(d):
    cards=d.get('cards');selected=d.get('selected')
    if not isinstance(cards,list) or len(cards)!=6 or not isinstance(selected,list) or len(selected)!=3 or len(set(selected))!=3:raise ValueError('require 6 cards and 3 unique selected IDs')
    ids={}
    for c in cards:
        if not all(isinstance(c.get(x),str) and c[x].strip() for x in FIELDS):raise ValueError('missing direction card fields')
        if c['id'] in ids or c['method'] not in METHODS:raise ValueError('invalid card ID/method')
        if c['method']=='reference' and not isinstance(c.get('reference'),str):raise ValueError('reference card requires verified reference locator')
        ids[c['id']]=c
    if any(sum(c['method']==m for c in cards)!=2 for m in METHODS):raise ValueError('two cards per method required')
    if any(i not in ids for i in selected):raise ValueError('unknown selection')
    errors=[]
    chosen=[ids[i] for i in selected]
    for i,a in enumerate(chosen):
        for b in chosen[i+1:]:
            delta=sum(a[k].strip().casefold()!=b[k].strip().casefold() for k in ('composition','typography','lighting','asset_strategy'))
            if delta<2:errors.append(f"{a['id']} vs {b['id']}: differs in fewer than two non-color design fields")
    return {'pass':not errors,'errors':errors,'note':'String-level diversity check only; verify actual visual differences and reference evidence manually.'}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('cards',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    try:r=check(json.loads(a.cards.read_text()))
    except (ValueError,OSError,TypeError) as e:p.error(str(e))
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(r,indent=2));print(json.dumps(r));sys.exit(0 if r['pass'] else 1)
if __name__=='__main__':main()
