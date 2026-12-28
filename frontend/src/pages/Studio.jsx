import {useEffect,useRef,useState} from 'react'
import {api} from '../services/api'
import RegionCanvas from '../components/RegionCanvas'
import Extras from '../components/Extras'
import Versions from '../components/Versions'
import Catalogue from '../components/Catalogue'
import {swatch} from '../components/swatch'
const TYPES=['Main Wall','Balcony','Pillar','Parapet Wall','Gate Area','Roof Edge','Railing','Window','Door']
const BEST={'Main Wall':['paint','texture'],Balcony:['stone','tile'],Pillar:['stone','texture'],'Parapet Wall':['paint','texture'],'Gate Area':['panel','stone'],'Roof Edge':['paint','texture'],Railing:['glass','metal']}
const TOOLS=[['select','Select'],['draw','Draw'],['auto','Auto-select'],['ref','Reference'],['plane','Perspective']]
const HINT={select:'Click a section to edit it. Drag the red points to reshape.',draw:'Click each corner. Click the first point to finish.',auto:'Drag a box around one section.',ref:'Click both ends of a length you know.',plane:'Click the 4 corners of one flat wall.'}
const COLORS=[['#f4f1ea','White'],['#e3cfa8','Beige'],['#c9c6c0','Light grey'],['#6e7076','Dark grey'],['#b5654a','Terracotta'],['#8fa58a','Sage green'],['#7f9bb3','Slate blue'],['#5a4032','Brown']]
const RATES=[['rate','Rate ₹'],['labour','Labour ₹'],['coverage','Coverage'],['wastage','Wastage %'],['coats','Coats'],['tile_w','Tile width ft'],['tile_h','Tile height ft']]
const Num=({label,value,save})=><label className="text-xs text-muted">{label}<input type="number" min="0" step="any" className="mt-1 w-full" defaultValue={value||''} placeholder="auto" onBlur={e=>+e.target.value!==(value||0)&&save(+e.target.value)}/></label>
export default function Studio({p,update,run,step,setMsg,live}){
 const [sel,setSel]=useState(p.regions[0]?.id??null),[picked,setMode]=useState(p.regions.length?'select':'draw'),[draft,setDraft]=useState([]),[refPts,setRefPts]=useState(null),[feet,setFeet]=useState(''),[mats,setMats]=useState([]),[cat,setCat]=useState('All'),[original,setOriginal]=useState(false),[corners,setCorners]=useState(null),[dims,setDims]=useState({})
 const walls=p.planes?.length?p.planes:p.plane?[p.plane]:[]
 const timer=useRef()
 const src=useRef('Hand-drawn'),marking=step===2,mode=marking?picked:'select'
 const loadMats=()=>api.get('/materials').then(r=>setMats(r.data)).catch(()=>setMsg('Could not load materials.'))
 useEffect(()=>{loadMats()},[])
 const r=p.regions.find(x=>x.id===sel),design=p.designs[p.active],a=r&&design[sel],opening=['Window','Door'].includes(r?.type)
 const start=m=>{src.current='Hand-drawn';setMode(m);setDraft([])}
 const finish=async()=>{if(draft.length<3)return setMsg('Add at least 3 points.');const id='R'+(Math.max(0,...p.regions.map(x=>+x.id.slice(1)))+1)
  if(await update({regions:[...p.regions,{id,type:'Main Wall',points:draft,source:src.current}]})){setSel(id);start('select')}}
 const patch=o=>update({regions:p.regions.map(x=>x.id===sel?{...x,...o}:x)})
 const stripped=()=>Object.fromEntries(Object.entries(p.designs).map(([n,d])=>{const c={...d};delete c[sel];return [n,c]}))
 const assign=m=>{const d={...design};m?d[sel]=m:delete d[sel];update({designs:{...p.designs,[p.active]:d}})}
 const auto=b=>run(async()=>{const res=await api.post(`/projects/${p.id}/segment`,b);src.current='SAM 2-assisted';setDraft(res.data.points);setMode('draw')})
 const field=(k,label)=><Num key={sel+k+r[k]} label={label} value={r[k]} save={v=>patch({[k]:k==='sides'?Math.min(4,Math.max(1,Math.round(v)||3)):v})}/>
 const chips=<div className="flex flex-wrap gap-1">{p.regions.map(x=><button key={x.id} className={x.id===sel?'go':''} onClick={()=>setSel(x.id)}>{x.id} {x.type}{x.confirmed?' ✓':''}</button>)}</div>
 const fits=mats.filter(m=>(cat==='All'||m.category===cat)&&r&&(m.unit==='running ft')===(r.type==='Railing')).sort((x,y)=>!!BEST[r?.type]?.includes(y.id)-!!BEST[r?.type]?.includes(x.id))
 return <div className="grid h-full min-h-0 gap-4 lg:grid-cols-[minmax(0,1fr)_21rem]">
  <section className="card flex min-h-0 flex-col gap-2 p-3">
   <div className="flex flex-wrap items-center gap-2">
    {marking?TOOLS.map(([m,l])=><button key={m} className={mode===m?'go':''} onClick={()=>start(m)}>{l}</button>)
    :<><Versions p={p} update={update}/><button onClick={()=>setOriginal(!original)}>{original?'Show preview':'Show original'}</button></>}
   </div>
   <div className="h-[55vh] md:h-auto md:min-h-0 md:flex-1"><RegionCanvas p={p} sel={sel} setSel={setSel} mode={mode} draft={draft} setDraft={setDraft} finish={finish} onBox={auto} onRef={d=>{setRefPts(d);start('select')}} onPlane={d=>{setCorners(d);start('select')}} src={!marking&&!original?live:null} movePoints={marking&&(points=>patch({points,...(r?.source&&r.source!=='Hand-drawn'&&{source:'AI, manually corrected'})}))}/></div>
   <div className="flex h-10 shrink-0 items-center gap-2 overflow-x-auto whitespace-nowrap">
    {marking&&<>
      {mode==='draw'&&draft.length>0&&<><button onClick={finish}>Finish region</button><button onClick={()=>setDraft(draft.slice(0,-1))}>Undo point</button></>}
      {refPts&&<><input type="number" min="0.1" step="any" className="w-32" placeholder="Length in ft" value={feet} onChange={e=>setFeet(e.target.value)}/><button className="go" onClick={async()=>+feet>0&&await update({reference:{points:refPts,feet:+feet}})&&setRefPts(null)}>Save reference</button></>}
      {corners&&<>{['width','height'].map(k=><input key={k} type="number" min="0.1" step="any" className="w-32" placeholder={`Wall ${k} ft`} value={dims[k]||''} onChange={e=>setDims({...dims,[k]:e.target.value})}/>)}<button className="go" onClick={async()=>+dims.width>0&&+dims.height>0&&await update({planes:[...walls,{points:corners,width:+dims.width,height:+dims.height}],plane:null})&&(setCorners(null),setDims({}))}>Save wall</button></>}</>}
    <p className="text-xs text-muted">{marking?HINT[mode]:'Pick a section, then a material. The photo updates as you choose.'}</p>
   </div>
  </section>
  <aside className="card min-h-0 overflow-y-auto">
  {marking?<><Extras p={p} update={update} run={run}/><h2 className="mb-2">Sections</h2>{p.regions.length?chips:<p className="text-muted">Press Auto-detect, or draw on the photo.</p>}
    {r&&<div className="mt-3 grid grid-cols-2 gap-2">
     <select className="col-span-2" value={r.type} onChange={e=>update({regions:p.regions.map(x=>x.id===sel?{...x,type:e.target.value}:x),designs:stripped()})}>{TYPES.map(t=><option key={t}>{t}</option>)}</select>
     <p className="col-span-2 text-xs text-muted">Outline: {r.source||'Hand-drawn'}</p>
     {field('w','Width / length ft')}{field('h','Height ft')}{r.type==='Pillar'&&<>{field('depth','Depth ft')}{field('sides','Exposed sides')}</>}{r.type==='Railing'&&field('extra','Extra running ft')}
     <button onClick={()=>patch({confirmed:true})}>Confirm region</button><button onClick={()=>{update({regions:p.regions.filter(x=>x.id!==sel),designs:stripped()});setSel(null)}}>Delete region</button></div>}
    <hr className="my-3 border-line"/><Num key={'door'+p.door_ft} label="Assumed door height ft" value={p.door_ft||7} save={v=>update({door_ft:v||7})}/>
    {p.reference&&<p className="mt-2">Reference: {p.reference.feet} ft <button onClick={()=>update({reference:null})}>Clear</button></p>}
    {walls.map((q,i)=><p key={i} className="mt-2">Wall {i+1}: {q.width} × {q.height} ft <button onClick={()=>update({planes:walls.filter((_,j)=>j!==i),plane:null})}>Clear</button></p>)}</>
  :<><p className="mb-2 text-xs text-amber-700">Demo rates, not market quotations.</p><Catalogue mats={mats} reload={loadMats}/>{chips}
    {!r?<p className="mt-3 text-muted">Select a section first.</p>:opening?<p className="mt-3 text-muted">Windows and doors are left as they are.</p>:<>
     {a&&<div className="mt-3"><p className="mb-1 font-semibold">Colour for {sel}</p><div className="flex flex-wrap items-center gap-2">
      {COLORS.map(([c,n])=><button key={c} title={n} aria-label={n} onClick={()=>assign({...a,color:c})} className={`h-8 w-8 p-0 ${a.color===c?'ring-2 ring-accent':''}`} style={{background:c}}/>)}
      <input type="color" aria-label="Custom colour" key={sel+p.active+a.id} defaultValue={a.color} className="h-8 w-12 p-1" onChange={e=>{const color=e.target.value;clearTimeout(timer.current);timer.current=setTimeout(()=>assign({...a,color}),600)}}/></div></div>}
     <select className="my-3 w-full" value={cat} onChange={e=>setCat(e.target.value)}>{['All',...new Set(mats.map(m=>m.category))].map(c=><option key={c}>{c}</option>)}</select>
     {a&&<details className="mb-3"><summary className="cursor-pointer font-semibold">Edit rates for {sel}</summary>
      <div className="mt-2 grid grid-cols-2 gap-2">{RATES.filter(([k])=>a.id==='tile'||!k.startsWith('tile')).map(([k,l])=><Num key={p.active+sel+a.id+k+a[k]} label={l} value={a[k]} save={v=>assign({...a,[k]:v})}/>)}</div>
      <button className="mt-2" onClick={()=>assign(null)}>Remove material</button></details>}
     <div className="flex flex-col gap-2">{fits.map(m=><button key={m.id} onClick={()=>assign({...m})} className={`flex gap-3 p-2 text-left ${a?.id===m.id?'border-accent ring-2 ring-accent':''}`}>
      <img src={swatch(m)} alt="" className="h-14 w-14 shrink-0"/><span className="min-w-0"><b>{m.name}</b>{BEST[r.type]?.includes(m.id)&&<em className="ml-2 rounded bg-green-100 px-1 text-xs not-italic text-green-800">Recommended</em>}
      <span className="block">₹{m.rate}/{m.unit} · covers {m.coverage}</span><span className="block text-xs text-muted">{m.description}</span></span></button>)}</div></>}</>}
  </aside></div>
}
