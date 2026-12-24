#!/usr/bin/env python3
"""Compile original asset inventory, prompt contracts, and import metadata; no fake sprites."""
import argparse,json,re
from pathlib import Path
from build_shots import PROFILE, nonempty
KINDS={'character','environment','prop','icon','sprite','ui','vfx'}
def compile_pack(p):
    if not isinstance(p,dict):raise ValueError('spec must be an object')
    project=nonempty(p.get('project'),'project');variant=nonempty(p.get('variant'),'variant')
    if variant not in PROFILE['variants']:raise ValueError('unknown variant')
    continuity=nonempty(p.get('continuity'),'continuity'); engine=nonempty(p.get('engine'),'engine')
    assets=p.get('assets')
    if not isinstance(assets,list) or not assets:raise ValueError('nonempty assets list required')
    result=[];ids=set()
    for a in assets:
        if not isinstance(a,dict):raise ValueError('asset must be object')
        id=nonempty(a.get('id'),'id');kind=nonempty(a.get('kind'),'kind')
        if not re.fullmatch('[a-z0-9][a-z0-9_-]*',id) or id in ids or kind not in KINDS:raise ValueError('bad or duplicate asset id/kind')
        ids.add(id); subject=nonempty(a.get('subject'),'subject');size=a.get('size')
        if not isinstance(size,list) or len(size)!=2 or any(isinstance(x,bool) or not isinstance(x,int) or not 16<=x<=4096 for x in size):raise ValueError('size must be two integers 16–4096')
        alpha=a.get('transparent',False)
        if not isinstance(alpha,bool):raise ValueError('transparent must be boolean')
        views=a.get('views',[])
        if not isinstance(views,list) or not all(isinstance(x,str) and x.strip() for x in views):raise ValueError('views must be strings')
        states=a.get('states',[])
        if not isinstance(states,list) or not all(isinstance(x,str) and x.strip() for x in states):raise ValueError('states must be strings')
        if kind=='sprite' and not states:raise ValueError('sprite requires states')
        art_direction=PROFILE['variants'][variant]
        if kind in ('character','sprite','icon','prop') and (alpha or views or states):
            art_direction={'arena-noir':'controlled dark ink and warm/cool hard shadow planes','pulp-kinetic':'bold contrasted shapes and selective accent','grounded-daylight':'clean silhouette, natural shading and minimal effects'}[variant]
        framing=' For views use orthographic camera, for sprite states lock camera, size, alignment and pivot; these constraints override cinematic perspective.' if views or states else ''
        background=' No environment or scene backdrop; continuity describes the subject, not surrounding scenery.' if alpha else ''
        base=f"Original {kind}: {subject}. {continuity}. {PROFILE['rendering']}. {art_direction}. Size target {size[0]}x{size[1]}; {'transparent isolated subject' if alpha else 'complete composition'}; readable shape at gameplay scale.{framing}{background}" 
        prompts=[{'name':x,'prompt':f'{base} Required {field}: {x}. Keep consistent proportions, colors and silhouette.'} for field,count in [('view',views),('state',states)] for x in count] or [{'name':'main','prompt':base}]
        for j,item in enumerate(prompts,1):
            item['output_path']=f'assets/{id}-{j:02d}.png' if len(prompts)>1 else f'assets/{id}.png'
        result.append({'id':id,'kind':kind,'width':size[0],'height':size[1],'transparent':alpha,'prompts':prompts,'negative':PROFILE['negative'],'output_paths':[item['output_path'] for item in prompts],'status':'planned_not_generated','pivot':'bottom-center' if kind=='sprite' else 'center','verify':['dimensions','alpha if required','silhouette at runtime scale','identity','license or origin']})
    return {'project':project,'engine':engine,'variant':variant,'assets':result,'note':'Manifest and prompts only. Render approved originals using available image tools; validate each asset before importing. Sprite states require frame alignment, actual animation timing and engine integration.'}
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('spec',type=Path);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    try:r=compile_pack(json.loads(a.spec.read_text()))
    except (OSError,ValueError) as e:ap.error(str(e))
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(r,ensure_ascii=False,indent=2));print(a.out)
if __name__=='__main__':main()
