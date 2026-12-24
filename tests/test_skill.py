import copy,json,os,shutil,subprocess,sys,tempfile,unittest,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from build_layout import compile_layout,TOKENS
from build_shots import compile_plan
from build_image import compile_image
from build_game_pack import compile_pack
from check_assets import check as check_assets
from check_directions import check as check_directions
from lint_static import lint
from audit_layout import contrast
from style_metrics import metrics,crop_norm
from pack_atlas import pack
from render_animatic import render
from PIL import Image
EX=ROOT/'assets/examples'
def load(n):return json.loads((EX/(n+'.json')).read_text())
class SkillTests(unittest.TestCase):
 def test_image(self):
  o=compile_image(json.loads((ROOT/'assets/example-image-brief.json').read_text()));self.assertIn('ink',o['prompt']);self.assertIn('negative',o)
 def test_shots(self):
  p=json.loads((ROOT/'assets/example-shot-plan.json').read_text());o=compile_plan(p);self.assertEqual(o['total_seconds'],7);self.assertEqual(o['shots'][1]['start_seconds'],2.5)
 def test_bad_duration(self):
  p=json.loads((ROOT/'assets/example-shot-plan.json').read_text());p['shots'][0]['duration']=-1
  with self.assertRaises(ValueError):compile_plan(p)
 def test_layouts(self):
  for k in ('web','app','deck','infographic','poster'):
   with self.subTest(k=k):
    s=compile_layout(load(k),EX);r,_=lint(s);self.assertTrue(r['pass'],r);self.assertIn('data-kind="'+k+'"',s)
 def test_variants(self):
  for variant,t in TOKENS['variants'].items():
   for a,b in [('text','canvas'),('text','surface'),('muted','canvas'),('muted','surface'),('on_accent','accent')]:self.assertGreaterEqual(contrast(t[a],t[b]),4.5)
   v=load('web');v['variant']=variant;self.assertTrue(lint(compile_layout(v,EX))[0]['pass'])
 def test_escape(self):
  v=load('web');v['title']='<script>alert(1)</script>';s=compile_layout(v,EX);self.assertNotIn('<script>alert',s);self.assertIn('&lt;script&gt;',s)
 def test_bad_image(self):
  v=load('poster');v['image']='../reference-board.jpg'
  with self.assertRaises(ValueError):compile_layout(v,EX)
 def test_data_validation(self):
  v=load('infographic');v['data'][0]['value']=-4
  with self.assertRaises(ValueError):compile_layout(v,EX)
 def test_directions(self):
  d=load('directions');self.assertTrue(check_directions(d)['pass']);a,b=d['cards'][0],d['cards'][3]
  for k in ('composition','typography','lighting','asset_strategy'):b[k]=a[k]
  self.assertFalse(check_directions(d)['pass'])
 def test_game(self):
  m=compile_pack(load('game'));self.assertEqual(len(m['assets'][0]['output_paths']),4);self.assertEqual(len(m['assets'][1]['output_paths']),3)
  with tempfile.TemporaryDirectory() as td:self.assertFalse(check_assets(m,Path(td))['pass'])
 def test_game_valid_assets(self):
  with tempfile.TemporaryDirectory() as td:
   t=Path(td);(t/'assets').mkdir();m={'assets':[{'id':'sprite','output_paths':['assets/s.png'],'width':32,'height':32,'transparent':True}]};Image.new('RGBA',(32,32),(0,0,0,0)).save(t/'assets/s.png');self.assertTrue(check_assets(m,t)['pass'])
 def test_atlas(self):
  with tempfile.TemporaryDirectory() as td:
   t=Path(td);files=[]
   for i in range(3):
    f=t/f'{i}.png';Image.new('RGBA',(20,30),(i,0,0,255)).save(f);files.append(f)
   pack(files,t/'atlas.png',t/'atlas.json',2,2);d=json.loads((t/'atlas.json').read_text());self.assertEqual((d['width'],d['height']),(42,62));self.assertEqual(d['frames'][2]['y'],32)
 def test_metrics(self):
  with Image.open(EX/'ridge-relay.png') as im:o=metrics(im.convert('RGB'),None)
  self.assertTrue(all(0<=x<=1 for x in o.values()))
 def test_taste_memory(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'prefs.json';cmd=[sys.executable,str(ROOT/'scripts/taste_memory.py'),'--store',str(p)]
   self.assertNotEqual(subprocess.run(cmd+['add','--scope','a','--preference','x'],capture_output=True).returncode,0)
   subprocess.run(cmd+['add','--scope','a','--preference','x','--consent'],check=True,capture_output=True)
   r=subprocess.check_output(cmd+['list','--scope','a']);self.assertEqual(json.loads(r)[0]['preference'],'x')
   self.assertEqual(json.loads(subprocess.check_output(cmd+['list','--scope','b'])),[])
 @unittest.skipUnless(shutil.which('node'),'node unavailable')
 def test_app_script(self):
  # Pure unit simulation of app state function; not a real-browser interaction test.
  s=compile_layout(load('app'),EX);_,p=lint(s);js=''.join(p.scripts)
  test="""const assert=require('assert');const panels=[{},{},{}];const mockTabs=panels.map((_,i)=>({attrs:{'aria-controls':'view-'+i},handlers:{},setAttribute(k,v){this.attrs[k]=v},getAttribute(k){return this.attrs[k]},addEventListener(k,v){this.handlers[k]=v},focus(){}}));const document={querySelectorAll(){return mockTabs},getElementById(id){return panels[Number(id.split('-')[1])]}};"""+js+""";document.querySelectorAll()[2].handlers.click();assert.equal(tabs[2].attrs['aria-selected'],'true');assert.equal(panels[0].hidden,true);assert.equal(panels[2].hidden,false);tabs[2].handlers.keydown({key:'ArrowRight',preventDefault(){}});assert.equal(tabs[0].attrs['aria-selected'],'true');"""
  subprocess.run(['node','-e',test],check=True,capture_output=True)
 @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'),'ffmpeg unavailable')
 def test_animatic(self):
  with tempfile.TemporaryDirectory() as td:
   f=Path(td)/'demo.mp4';r=render(load('animatic'),EX,f,320,180,24);self.assertEqual(r['frames'],72)
   p=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,nb_frames:format=duration','-of','json',str(f)]));self.assertEqual(len(p['streams']),1);self.assertEqual(p['streams'][0]['codec_type'],'video');self.assertAlmostEqual(float(p['format']['duration']),3,places=2)
 @unittest.skipUnless(shutil.which('node') and os.environ.get('CODEX_PRIMARY_RUNTIME_NODE_MODULES'),'Artifact Tool unavailable')
 def test_pptx_export(self):
  import re,xml.etree.ElementTree as ET
  with tempfile.TemporaryDirectory() as td:
   t=Path(td);f=t/'demo.pptx'
   subprocess.run(['node',str(ROOT/'scripts/build_pptx.mjs'),str(EX/'deck.json'),str(f),str(t/'previews')],check=True,capture_output=True)
   with zipfile.ZipFile(f) as z:
    self.assertIsNone(z.testzip())
    slides=[n for n in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',n)]
    charts=[n for n in z.namelist() if re.search(r'/charts/chart\d+\.xml$',n)]
    self.assertEqual(len(slides),3);self.assertEqual(len(charts),1)
    x=ET.fromstring(z.read(charts[0]));ns={'c':'http://schemas.openxmlformats.org/drawingml/2006/chart'}
    nums=[float(v.text) for v in x.findall('.//c:val//c:numCache/c:pt/c:v',ns)]
    self.assertEqual(nums,[3,2,1]);self.assertTrue(any(n.endswith('.xlsx') for n in z.namelist()))
    self.assertIn('Ridge Relay',z.read(slides[0]).decode())
   self.assertEqual(len(list((t/'previews').glob('slide-*.png'))),3)
if __name__=='__main__':unittest.main()
