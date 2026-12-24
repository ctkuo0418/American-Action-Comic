#!/usr/bin/env python3
"""Compile a validated brief into an original still-image prompt."""
import argparse,json,re
from pathlib import Path
from build_shots import PROFILE, nonempty

def compile_image(b):
    if not isinstance(b,dict): raise ValueError("brief must be an object")
    v={k:nonempty(b.get(k),k) for k in ("subject","action","camera","setting","aspect_ratio","variant","fx","continuity")}
    if v["variant"] not in PROFILE["variants"]: raise ValueError("unknown variant")
    if not re.fullmatch(r"[1-9][0-9]*:[1-9][0-9]*",v["aspect_ratio"]): raise ValueError("aspect ratio must be W:H")
    prompt=(f'Original subject: {v["subject"]}. Action: {v["action"]}. Composition: {v["camera"]}. '
        f'Environment and light: {v["setting"]}. {PROFILE["rendering"]}; {PROFILE["depth"]}; '
        f'{PROFILE["variants"][v["variant"]]}. FX: {v["fx"]}. Continuity: {v["continuity"]}. '
        f'Frame {v["aspect_ratio"]}; no accidental bars or overlay text.')
    return {"prompt":prompt,"negative":PROFILE["negative"],"variant":v["variant"],"aspect_ratio":v["aspect_ratio"],"note":"Prompt only, not a generated image."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("brief",type=Path);p.add_argument("--out",required=True,type=Path);a=p.parse_args()
    try:r=compile_image(json.loads(a.brief.read_text(encoding="utf-8")))
    except (ValueError,OSError) as e:p.error(str(e))
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Compiled image prompt: {a.out}")
if __name__=="__main__":main()
