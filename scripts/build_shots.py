#!/usr/bin/env python3
"""Validate original shot plans and compile provider-neutral keyframe / video prompts."""
import argparse, json, math, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILE = json.loads((ROOT / "assets/style-profile.json").read_text())
FIELDS = ("id", "subject", "start", "action", "end", "camera", "fx")

def nonempty(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be nonempty text")
    return value.strip().rstrip(".。") or value.strip()

def compile_plan(plan):
    if not isinstance(plan, dict):
        raise ValueError("plan must be an object")
    project, ratio, variant, continuity = [nonempty(plan.get(k), k) for k in ("project","aspect_ratio","variant","continuity")]
    if not re.fullmatch(r"[1-9][0-9]*:[1-9][0-9]*", ratio):
        raise ValueError("aspect_ratio must have format W:H")
    if variant not in PROFILE["variants"]:
        raise ValueError("unknown variant: " + variant)
    shots = plan.get("shots")
    if not isinstance(shots, list) or not shots:
        raise ValueError("shots must be a nonempty list")
    result, ids, t = [], set(), 0.0
    style = f'{PROFILE["rendering"]}; {PROFILE["depth"]}; {PROFILE["variants"][variant]}. Approximate style palette roles (adapt to actual subject): ink, ambient neutral, ground, hero accent, highlight, secondary.'
    for s in shots:
        if not isinstance(s, dict):
            raise ValueError("each shot must be an object")
        v = {k: nonempty(s.get(k), k) for k in FIELDS}
        if v["id"] in ids: raise ValueError("duplicate shot id: "+v["id"])
        ids.add(v["id"])
        d = s.get("duration")
        if isinstance(d, bool) or not isinstance(d,(float,int)) or not math.isfinite(d) or not (0 < d <= 60):
            raise ValueError("duration must be >0 and <=60 seconds")
        base=f'Original design. {v["subject"]}. {continuity}. {style} Camera: {v["camera"]}. Canvas {ratio}.'
        result.append({"id":v["id"],"start_seconds":round(t,3),"end_seconds":round(t+d,3),
            "keyframe_prompt":f'{base} Starting pose: {v["start"]}. Show the primary subject clearly; no implied animation blur unless essential.',
            "end_keyframe_prompt":f'{base} Ending pose: {v["end"]}. Keep identity, lighting, costume and scale consistent.',
            "video_prompt":f'{base} Over {d:g} seconds: start state: {v["start"]}; action: {v["action"]}; end state: {v["end"]}. Effects: {v["fx"]}. One readable action; maintain spatial continuity.',
            "negative":PROFILE["negative"]})
        t+=d
    return {"project":project,"variant":variant,"aspect_ratio":ratio,"total_seconds":round(t,3),"shots":result,
            "note":"Prompts only; no images or video generated. Adapt provider syntax and verify identity/continuity visually."}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("plan",type=Path); ap.add_argument("--out",type=Path,required=True)
    a=ap.parse_args()
    try: result=compile_plan(json.loads(a.plan.read_text(encoding="utf-8")))
    except (ValueError,OSError) as e: ap.error(str(e))
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f'Compiled {len(result["shots"])} shots, {result["total_seconds"]} seconds: {a.out}')
if __name__=="__main__": main()
