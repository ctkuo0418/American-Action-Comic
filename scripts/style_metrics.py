#!/usr/bin/env python3
"""Measure image/video palette and edge proxies; no ML aesthetics or identity inference."""
import argparse, json, math, statistics, subprocess
from pathlib import Path
from io import BytesIO
from PIL import Image

def crop_norm(s):
    try: x,y,w,h=map(float,s.split(","))
    except ValueError: raise argparse.ArgumentTypeError("crop expects x,y,w,h normalized")
    if not all(math.isfinite(v) for v in (x,y,w,h)) or min(x,y)<0 or min(w,h)<=0 or x+w>1.00001 or y+h>1.00001:
        raise argparse.ArgumentTypeError("crop outside image")
    return x,y,w,h

def sample(path, n):
    if path.suffix.lower() not in {".mp4",".webm",".mov",".mkv",".avi",".m4v"}:
        with Image.open(path) as im: yield 0, im.convert("RGB")
        return
    cmd=["ffprobe","-v","error","-show_entries","format=duration","-of","json",str(path)]
    duration=float(json.loads(subprocess.check_output(cmd))["format"]["duration"])
    if not math.isfinite(duration) or duration<=0: raise ValueError("invalid video duration")
    for i in range(n):
        t=duration*(i+0.5)/n
        data=subprocess.check_output(["ffmpeg","-v","error","-ss",str(t),"-i",str(path),"-an","-frames:v","1","-f","image2pipe","-vcodec","png","-threads","1","pipe:1"])
        with Image.open(BytesIO(data)) as im: yield round(t,3), im.convert("RGB")

def metrics(im, crop):
    if crop:
        x,y,w,h=crop; W,H=im.size
        im=im.crop((round(x*W),round(y*H),round((x+w)*W),round((y+h)*H)))
    if min(im.size)<2: raise ValueError("active crop is too small")
    im.thumbnail((320,320))
    W,H=im.size
    pix=list(im.get_flattened_data() if hasattr(im, 'get_flattened_data') else im.getdata())
    l=[.2126*r+.7152*g+.0722*b for r,g,b in pix]
    n=len(pix)
    dark=sum(v<55 for v in l)/n
    bright=sum(v>200 for v in l)/n
    sat=[(max(p)-min(p))/max(p) if max(p) else 0 for p in pix]
    warm=sum(r>b+35 and r>g and g>b+8 for r,g,b in pix)/n
    low_sat=sum(s<.20 for s in sat)/n
    edge_count=sum(abs(l[i]-l[i+1])>28 for i in range(n-1) if (i+1)%W)+sum(abs(l[i]-l[i+W])>28 for i in range(n-W))
    edge_total=H*(W-1)+(H-1)*W
    ordered=sorted(l)
    return dict(mean_luma=statistics.fmean(l)/255,dark_fraction=dark,bright_fraction=bright,mean_saturation=statistics.fmean(sat),warm_fraction=warm,low_saturation_fraction=low_sat,edge_proxy=edge_count/edge_total,luma_span=(ordered[int(.95*(n-1))]-ordered[int(.05*(n-1))])/255)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path); p.add_argument("--out",required=True,type=Path); p.add_argument("--crop",type=crop_norm); p.add_argument("--samples",type=int,default=10); p.add_argument("--baseline",type=Path)
    a=p.parse_args()
    if not 1<=a.samples<=60: p.error("samples must be 1..60")
    try:
        frames=[{"seconds":t,**metrics(im,a.crop)} for t,im in sample(a.input,a.samples)]
        summary={k:round(statistics.fmean(f[k] for f in frames),5) for k in frames[0] if k!="seconds"}
        r={"filename":a.input.name,"crop_normalized":a.crop,"summary":summary,"frames":frames,
           "limitations":"Approximate RGB luma/edge/saturation proxies on resized active frames. Edge proxy is not ink quality; warm fraction is subject-dependent; not an aesthetic score or comparison of identity. Crop packaging explicitly."}
        if a.baseline:
            base=json.loads(a.baseline.read_text())["summary"]
            r["delta_from_baseline"]={k:round(v-base[k],5) for k,v in summary.items() if k in base}
            r["review_flags"]=[f"{k}: large diagnostic shift ({v:+.2f}); inspect visually, may be content-driven" for k,v in r["delta_from_baseline"].items() if abs(v)>=.15]
        a.out.parent.mkdir(parents=True,exist_ok=True)
        a.out.write_text(json.dumps(r,indent=2)+"\n")
        print(json.dumps(summary,indent=2))
    except (OSError,ValueError,KeyError,subprocess.CalledProcessError) as e: p.error(str(e))
if __name__=="__main__": main()
