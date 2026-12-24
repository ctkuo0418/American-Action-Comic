#!/usr/bin/env python3
"""Pack existing approved same-size sprite frames losslessly into a PNG grid plus JSON coordinates."""
import argparse,json,math
from pathlib import Path
from PIL import Image
def pack(paths,out,meta,columns=4,padding=2):
    if not paths or not 1<=columns<=32 or not 0<=padding<=16:raise ValueError('invalid frame list/columns/padding')
    if len(paths)>256:raise ValueError('maximum 256 frames')
    frames=[]
    for p in paths:
        if p.name=='reference-board.jpg':raise ValueError('private reference images are not game assets')
        with Image.open(p) as im: frames.append(im.convert('RGBA'))
    w,h=frames[0].size
    if any(im.size!=(w,h) for im in frames):raise ValueError('all sprite frames must match size and pivot')
    cols=min(columns,len(frames));rows=math.ceil(len(frames)/cols)
    W=cols*(w+padding)-padding;H=rows*(h+padding)-padding
    if W>8192 or H>8192:raise ValueError('atlas exceeds 8192px')
    sheet=Image.new('RGBA',(W,H));coords=[]
    for i,im in enumerate(frames):
        x=(i%cols)*(w+padding);y=(i//cols)*(h+padding)
        sheet.paste(im,(x,y));coords.append({'frame':i,'x':x,'y':y,'width':w,'height':h,'source':paths[i].name})
    out.parent.mkdir(parents=True,exist_ok=True);meta.parent.mkdir(parents=True,exist_ok=True)
    sheet.save(out,'PNG');meta.write_text(json.dumps({'width':W,'height':H,'frame_width':w,'frame_height':h,'padding':padding,'frames':coords,'note':'No scaling, rotation, invented frames or automatic pivot inference.'},indent=2))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('images',nargs='+',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--meta',type=Path,required=True);p.add_argument('--columns',type=int,default=4);p.add_argument('--padding',type=int,default=2);a=p.parse_args()
    try:pack(a.images,a.out,a.meta,a.columns,a.padding)
    except (ValueError,OSError) as e:p.error(str(e))
if __name__=='__main__':main()
