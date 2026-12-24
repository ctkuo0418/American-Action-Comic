/* Produce an editable draft PPTX plus actual per-slide previews. Requires @oai/artifact-tool. */
import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const [specArg,outArg,previewArg]=process.argv.slice(2);
if(!specArg||!outArg||!previewArg){console.error('Usage: node build_pptx.mjs deck.json output.pptx preview-dir');process.exit(2);}
const require=createRequire(import.meta.url);
const resolve=(name)=>process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES?require.resolve(name,{paths:[process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES]}):require.resolve(name);
const {Presentation,PresentationFile}=await import(pathToFileURL(resolve('@oai/artifact-tool')).href);
const spec=JSON.parse(await fs.readFile(specArg,'utf8'));const tokens=JSON.parse(await fs.readFile(path.join(root,'assets/design-tokens.json'),'utf8'));
if(spec.kind!=='deck'||!Array.isArray(spec.slides)||!spec.slides.length||spec.slides.length>20||!tokens.variants[spec.variant])throw Error('Invalid deck spec');
const c=tokens.variants[spec.variant], p=Presentation.create({slideSize:{width:1280,height:720}});
const line={style:'solid',fill:'none',width:0};
const box=(s,name,content,left,top,width,height,size,color=c.text,bold=false)=>{
 if(typeof content!=='string'||!content.trim())throw Error('Missing text '+name);
 const sh=s.shapes.add({name,geometry:'textbox',position:{left,top,width,height},fill:'none',line});
 sh.text=content;sh.text.style={fontFamily:'Arial',fontSize:size+'pt',bold,color,verticalAlignment:'middle'};return sh;
};
function rect(s,name,left,top,width,height,fill){return s.shapes.add({name,geometry:'rect',position:{left,top,width,height},fill,line});}
async function image(slide,x){
 if(!x.image)return false;
 const base=path.dirname(path.resolve(specArg));const f=path.resolve(base,x.image);
 if(!f.startsWith(base+path.sep)||path.basename(f)==='reference-board.jpg'||!x.alt)throw Error('Image must be approved local artwork with alt text');
 const bytes=await fs.readFile(f);const ext=path.extname(f).toLowerCase();if(!['.png','.jpg','.jpeg'].includes(ext))throw Error('PPTX image must be PNG/JPEG');
 slide.images.add({blob:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),contentType:ext==='.png'?'image/png':'image/jpeg',alt:x.alt,fit:'cover',position:{left:0,top:0,width:1280,height:720}});
 return true;
}
for(let i=0;i<spec.slides.length;i++){
 const x=spec.slides[i];if(typeof x.title!=='string'||x.title.length>78)throw Error('Shorten slide title before building');const s=p.slides.add();s.background.fill=c.canvas;
 if(x.layout==='cover'){
  if(i!==0)throw Error('Cover must be first');
  const hasArt=await image(s,x);const w=hasArt?412:1100;
  if(hasArt)rect(s,'Title background',0,0,500,720,c.canvas);
  box(s,'Title',x.title,48,245,w,134,48,c.text,true);
  if(x.subtitle)box(s,'Subtitle',x.subtitle,48,400,w,100,23,c.muted);
 } else {
  box(s,'Title',x.title,60,44,1150,92,34,c.text,true);
  if(x.subtitle)box(s,'Subtitle',x.subtitle,60,146,1150,56,20,c.muted);
  if(x.layout==='bullets'){
   if(!Array.isArray(x.points)||x.points.length<1||x.points.length>5||x.points.some(t=>typeof t!=='string'||t.length>118))throw Error('1–5 concise points required');
   x.points.forEach((t,j)=>{rect(s,'Ink accent '+j,70,235+j*82,9,50,c.accent);box(s,'Point '+(j+1),t,102,225+j*82,1080,68,24,c.text);});
  }else if(x.layout==='bars'){
   if(!Array.isArray(x.data)||!x.data.length||x.data.length>7||!x.unit||!x.source||x.data.some(y=>typeof y.label!=='string'||!Number.isFinite(y.value)||y.value<0))throw Error('Chart data, unit, source required');
   s.charts.add('bar',{position:{left:70,top:224,width:1135,height:375},categories:x.data.map(a=>a.label),series:[{name:x.unit,values:x.data.map(a=>a.value),fill:c.accent}],hasLegend:false,dataLabels:{showValue:true,position:'outEnd',textStyle:{fontSize:'18pt',color:c.text}},xAxis:{textStyle:{fontSize:'18pt',color:c.text}},yAxis:{textStyle:{fontSize:'15pt',color:c.text},majorGridlines:{style:'solid',fill:c.line,width:1}}});
   box(s,'Source',x.source+' ('+x.unit+')',60,640,1150,40,12,c.muted);
  } else throw Error('Unsupported slide layout '+x.layout);
 }
}
await fs.mkdir(path.dirname(path.resolve(outArg)),{recursive:true});await fs.mkdir(previewArg,{recursive:true});
for(const [i,s] of p.slides.items.entries()){
 const png=await p.export({slide:s,format:'png',scale:1});await fs.writeFile(path.join(previewArg,'slide-'+String(i+1).padStart(2,'0')+'.png'),new Uint8Array(await png.arrayBuffer()));
 const layout=await s.export({format:'layout'});await fs.writeFile(path.join(previewArg,'slide-'+String(i+1).padStart(2,'0')+'.json'),await layout.text());
}
await (await PresentationFile.exportPptx(p)).save(outArg);
console.log('Editable draft PPTX:',outArg,'slides:',p.slides.items.length);
