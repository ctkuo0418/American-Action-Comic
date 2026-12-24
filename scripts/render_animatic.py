#!/usr/bin/env python3
"""Render a silent, timed still-image animatic from approved frames (not full animation)."""
import argparse,json,math,re,shutil,subprocess,tempfile
from pathlib import Path
from PIL import Image
def run(cmd):subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
def render(plan,root,out,width=1280,height=720,fps=24):
    if not isinstance(plan,dict) or not isinstance(plan.get('shots'),list) or not plan['shots']:raise ValueError('nonempty shots required')
    if width%2 or height%2 or not 160<=width<=3840 or not 160<=height<=2160 or not 12<=fps<=60:raise ValueError('invalid even dimensions or fps')
    seen=set();total=0;entries=[]
    for s in plan['shots']:
        id=s.get('id');d=s.get('duration');name=s.get('image');motion=s.get('motion','hold')
        if not isinstance(id,str) or not re.fullmatch(r'[A-Za-z0-9_-]+',id) or id in seen:raise ValueError('invalid shot ID')
        if isinstance(d,bool) or not isinstance(d,(int,float)) or not math.isfinite(d) or not 1/fps<=d<=60:raise ValueError('invalid duration')
        if motion not in ('hold','push-in'):raise ValueError('unknown motion')
        if not isinstance(name,str):raise ValueError('image required')
        p=(root/name).resolve()
        if not p.is_relative_to(root.resolve()) or not p.is_file() or p.name=='reference-board.jpg':raise ValueError('use approved local original frame, not private board')
        with Image.open(p) as im:im.verify()
        seen.add(id);frames=max(1,round(d*fps));total+=frames;entries.append((p,frames,motion))
    if total>fps*600:raise ValueError('maximum 10-minute animatic')
    ff=shutil.which('ffmpeg')
    if not ff:raise ValueError('ffmpeg required')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)
        for i,(path,frames,motion) in enumerate(entries):
            # Preserve full artwork, padded if ratio differs. Slow centered push-in on requested beats.
            vf=f'scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=0x18191B,setsar=1'
            if motion=='push-in':vf+=f",zoompan=z='min(1.07,1+0.07*on/{max(1,frames-1)})':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={frames}:s={width}x{height}:fps={fps}"
            else:vf+=f',fps={fps}'
            run([ff,'-v','error','-y','-loop','1','-framerate',str(fps),'-i',str(path),'-vf',vf,'-frames:v',str(frames),'-an','-c:v','libx264','-pix_fmt','yuv420p','-threads','1',str(tmp/f'{i:03}.mp4')])
        (tmp/'list.txt').write_text(''.join(f"file '{i:03}.mp4'\n" for i in range(len(entries))))
        run([ff,'-v','error','-y','-f','concat','-safe','1','-i',str(tmp/'list.txt'),'-c','copy','-movflags','+faststart',str(out)])
    return {'frames':total,'duration_seconds':total/fps,'fps':fps,'width':width,'height':height,'audio':False,'kind':'still-image animatic'}
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('plan',type=Path);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--width',type=int,default=1280);ap.add_argument('--height',type=int,default=720);ap.add_argument('--fps',type=int,default=24);a=ap.parse_args()
    try:r=render(json.loads(a.plan.read_text()),a.plan.resolve().parent,a.out,a.width,a.height,a.fps)
    except (ValueError,OSError,subprocess.CalledProcessError) as e:ap.error(str(e))
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
