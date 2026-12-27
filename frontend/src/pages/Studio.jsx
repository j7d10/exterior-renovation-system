import {useEffect,useRef,useState} from 'react'
import Extras from '../components/Extras'
import {api} from '../services/api'
import RegionCanvas from '../components/RegionCanvas'
import Versions from '../components/Versions'
import {swatch} from '../components/swatch'
const TYPES=['Main Wall','Balcony','Pillar','Parapet Wall','Gate Area','Roof Edge','Railing','Window','Door']
const Num=({label,value,save})=><label className="text-sm">{label}<br/><input className="w-28" type="number" min="0" step="any" defaultValue={value||''} placeholder="auto" onBlur={e=>+e.target.value!==(value||0)&&save(+e.target.value)}/></label>
export default function Studio({p,update,run,step,go,setMsg}){
 const [sel,setSel]=useState(null),[picked,setMode]=useState('select'),[draft,setDraft]=useState([]),[refPts,setRefPts]=useState(null),[feet,setFeet]=useState(''),[mats,setMats]=useState([]),[cat,setCat]=useState('All')
 const marking=step===2,mode=marking?picked:'select'
 useEffect(()=>{run(async()=>setMats((await api.get('/materials')).data))},[])
 const r=p.regions.find(x=>x.id===sel),design=p.designs[p.active],a=r&&design[sel]
 const src=useRef('Hand-drawn')
 const start=m=>{src.current='Hand-drawn';setMode(m);setDraft([])}
 const finish=async()=>{if(draft.length<3)return setMsg('Add at least 3 points.');const id='R'+(Math.max(0,...p.regions.map(x=>+x.id.slice(1)))+1)
  if(await update({regions:[...p.regions,{id,type:'Main Wall',points:draft,source:src.current}]})){setSel(id);start('select')}}
 const patch=o=>update({regions:p.regions.map(x=>x.id===sel?{...x,...o}:x)})
 const stripped=()=>Object.fromEntries(Object.entries(p.designs).map(([n,d])=>{const c={...d};delete c[sel];return [n,c]}))
 const assign=m=>{const d={...design};m?d[sel]=m:delete d[sel];update({designs:{...p.designs,[p.active]:d}})}
 const auto=b=>run(async()=>{const res=await api.post(`/projects/${p.id}/segment`,b);src.current='SAM 2-assisted';setDraft(res.data.points);setMode('draw')})
 const field=(k,label)=><Num key={sel+k+r[k]} label={label} value={r[k]} save={v=>patch({[k]:k==='sides'?Math.min(4,Math.max(1,Math.round(v)||3)):v})}/>
 return <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
  <RegionCanvas p={p} sel={sel} setSel={setSel} mode={mode} draft={draft} setDraft={setDraft} finish={finish} onBox={auto} onRef={d=>{setRefPts(d);start('select')}} movePoints={marking&&(points=>patch({points,...(r?.source&&r.source!=='Hand-drawn'&&{source:'AI, manually corrected'})}))}/>
  {marking?<div><h2>Mark sections</h2><Extras p={p} update={update} run={run}/>
   <div className="flex flex-wrap gap-2">{[['select','Select / edit'],['draw','Draw polygon'],['auto','Auto-select'],['ref','Set reference']].map(([m,l])=><button key={m} className={mode===m?'go':''} onClick={()=>start(m)}>{l}</button>)}</div>
   <p className="my-2 text-sm text-white/70">{{select:'Click a region, then drag its red points.',draw:'Click each corner, then finish (or click the first point).',auto:'Drag a box around one section.',ref:'Click both ends of a length you know.'}[mode]}</p>
   {mode==='draw'&&<div className="flex gap-2"><button className="go" onClick={finish}>Finish region</button><button onClick={()=>setDraft(draft.slice(0,-1))}>Undo point</button></div>}
   {refPts&&<div className="my-2 flex gap-2"><input type="number" min="0.1" step="any" placeholder="Length in ft" value={feet} onChange={e=>setFeet(e.target.value)}/><button className="go" onClick={async()=>+feet>0&&await update({reference:{points:refPts,feet:+feet}})&&setRefPts(null)}>Save reference</button></div>}
   {p.reference&&<p className="my-2">Reference: {p.reference.feet} ft <button onClick={()=>update({reference:null})}>Clear</button></p>}
   <Num key={'door'+p.door_ft} label="Door height ft" value={p.door_ft||7} save={v=>update({door_ft:v||7})}/>
   <div className="my-3 flex flex-wrap gap-2">{p.regions.map(x=><button key={x.id} className={x.id===sel?'go':''} onClick={()=>setSel(x.id)}>{x.id} {x.type}{x.confirmed?' ✓':''}</button>)}</div>
   {r&&<div className="flex flex-wrap items-end gap-2"><p className="w-full text-sm">Outline: {r.source||'Hand-drawn'}</p><select value={r.type} onChange={e=>update({regions:p.regions.map(x=>x.id===sel?{...x,type:e.target.value}:x),designs:stripped()})}>{TYPES.map(t=><option key={t}>{t}</option>)}</select>
    {field('w','Width / length ft')}{field('h','Height ft')}{r.type==='Pillar'&&<>{field('depth','Depth ft')}{field('sides','Exposed sides')}</>}{r.type==='Railing'&&field('extra','Extra running ft')}
    <button onClick={()=>patch({confirmed:true})}>Confirm region</button><button onClick={()=>{update({regions:p.regions.filter(x=>x.id!==sel),designs:stripped()});setSel(null)}}>Delete region</button></div>}
   <button className="go mt-4" onClick={()=>go(3)}>Choose materials</button></div>
  :<div><h2>Materials</h2><p className="text-sm text-amber-300">Demo rates, not market quotations. Edit them to match local prices.</p><Versions p={p} update={update}/><p>{r?`Selected: ${r.id} ${r.type}`:'Click a region on the photo.'}</p>
   <select value={cat} onChange={e=>setCat(e.target.value)}>{['All',...mats.map(m=>m.category)].map(c=><option key={c}>{c}</option>)}</select>
   {a&&<div className="my-3 flex flex-wrap gap-2">{[['rate','Rate ₹'],['labour','Labour ₹'],['coverage','Coverage'],['wastage','Wastage %'],['coats','Coats'],['tile_w','Tile width ft'],['tile_h','Tile height ft']].map(([k,l])=><Num key={p.active+sel+a.id+k+a[k]} label={l} value={a[k]} save={v=>assign({...a,[k]:v})}/>)}<button onClick={()=>assign(null)}>Remove material</button></div>}
   {mats.filter(m=>(cat==='All'||m.category===cat)&&(!r||((m.unit==='running ft')===(r.type==='Railing')&&!['Window','Door'].includes(r.type)))).map(m=><div key={m.id} className="flex gap-3 border-t border-white/10 py-2"><img src={swatch(m)} alt="" className="h-12 w-12"/><div><b>{m.name}</b><p className="text-sm">{m.description}. ₹{m.rate}/{m.unit}, covers {m.coverage}</p><button disabled={!r} onClick={()=>assign({...m})}>{a?.id===m.id?'Applied':'Apply material'}</button></div></div>)}
   <button className="go mt-3" onClick={()=>go(4)}>Generate preview</button></div>}
 </div>
}
