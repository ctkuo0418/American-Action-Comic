#!/usr/bin/env python3
"""Validate generated game asset manifest: dimensions, image integrity and transparency."""
import argparse,json,sys
from pathlib import Path
from PIL import Image
def check(manifest,base):
    out=[]
    for a in manifest['assets']:
        for rel in a.get('output_paths', [a.get('output_path')]):
            issues=[];p=(base/rel).resolve()
            if not p.is_relative_to(base.resolve()):issues.append('path escapes asset root')
            elif not p.is_file():issues.append('missing')
            else:
                try:
                    with Image.open(p) as im:
                        im.load()
                        if im.size!=(a['width'],a['height']):issues.append(f'dimensions {im.size} do not match target')
                        if a['transparent'] and ('A' not in im.getbands() or im.getchannel('A').getextrema()[0]==255):issues.append('no transparent pixels')
                except (OSError,ValueError) as exc:issues.append('invalid image: '+str(exc))
            out.append({'id':a['id'],'path':rel,'issues':issues})
    return {'pass':not any(x['issues'] for x in out),'assets':out,'note':'File checks do not establish art quality, consistent animation or licensing.'}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('--base',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    r=check(json.loads(a.manifest.read_text()),a.base);a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(r,indent=2));print(json.dumps(r));sys.exit(0 if r['pass'] else 1)
if __name__=='__main__':main()
