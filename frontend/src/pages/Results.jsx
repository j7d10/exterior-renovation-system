import {useEffect,useState} from 'react'
import {api} from '../services/api'
import Versions from '../components/Versions'
const money=n=>n==null?'-':'₹'+n.toLocaleString('en-IN',{maximumFractionDigits:2})
const COLS=[['Section',r=>`${r.id} ${r.section}`],['Material',r=>r.material||'-'],['Area / length',r=>`${r.amount} ${r.unit}`],['Method',r=>r.method],['Coverage',r=>r.coverage??'-'],['Base qty',r=>r.qty_base??'-'],['Waste qty',r=>r.qty_waste??'-'],['Quantity',r=>r.qty_final==null?'-':`${r.qty_final} ${r.qty_unit}`],['Wastage',r=>r.wastage==null?'-':r.wastage+'%'],['Material rate',r=>money(r.rate)],['Material cost',r=>money(r.material_cost)],['Labour rate',r=>money(r.labour_rate)],['Labour cost',r=>money(r.labour_cost)],['Total',r=>money(r.total)]]
export default function Results({p,update,run,step,go}){
 const [e,setE]=useState(null),[after,setAfter]=useState(''),[ai,setAi]=useState(''),[busy,setBusy]=useState(false),[pos,setPos]=useState(50)
 const chosen=Object.entries(p.designs[p.active]),has=chosen.length>0
 useEffect(()=>{setE(null);setAfter('');setAi('');run(async()=>{if(has){const d=(await api.post(`/projects/${p.id}/redesign`)).data,t='?'+Date.now();setAfter(d.redesigned+t);if(d.ai)setAi(d.ai+t)}setE((await api.post(`/projects/${p.id}/estimation`)).data)})},[p,step])
 const makeAI=async()=>{setBusy(true);await run(async()=>setAi((await api.post(`/projects/${p.id}/ai`,null,{params:{fresh:!!ai}})).data.url+'?'+Date.now()));setBusy(false)}
 const sum=k=>Object.values(e?.categories||{}).reduce((t,c)=>t+c[k],0),shown=ai||after
 return <div><h2>{['Before and after','Cost estimate','Project report'][step-4]}</h2><p className="text-white/50">{p.name} · {p.created} · {p.active}</p><Versions p={p} update={update}/>
  {step!==4&&e&&<div className="my-4 grid gap-4 sm:grid-cols-3">{[['Grand total',e.grand_total],['Materials',sum('material')],['Labour',sum('labour')]].map(([l,v])=><div key={l} className="card"><p className="text-white/50">{l}</p><b className="text-3xl">{money(v)}</b></div>)}</div>}
  {step!==5&&<div className="card mx-auto max-w-4xl">
   {shown&&<div className="mb-4 grid gap-3 sm:grid-cols-2"><figure><img src={p.image} alt="Before"/><figcaption>Before</figcaption></figure><figure><img src={shown} alt="After"/><figcaption>After ({ai?'AI-generated':'material overlay'})</figcaption></figure></div>}
   <div className="relative"><img src={p.image} alt="Original" className="block w-full"/>
    {shown&&<><img src={shown} alt="Redesign" className="absolute inset-0 h-full w-full" style={{clipPath:`inset(0 0 0 ${pos}%)`}}/><div className="absolute inset-y-0 w-0.5 bg-white" style={{left:pos+'%'}}/>
    <input type="range" aria-label="Compare before and after" value={pos} onChange={v=>setPos(+v.target.value)} className="absolute inset-0 h-full w-full cursor-ew-resize !p-0 opacity-0"/></>}</div>
   <p className="mt-3 text-sm text-white/50">{has?`Drag to compare. Left: original. Right: ${ai?'AI-generated concept':'material overlay'}.`:'Apply a material first.'}</p>
   <ul className="my-3">{chosen.map(([id,m])=><li key={id}>{id} {p.regions.find(r=>r.id===id)?.type}: <b>{m.name}</b></li>)}</ul>
   <button className="go" disabled={!has||busy} onClick={makeAI}>{busy?'Generating, please wait…':ai?'Regenerate AI preview':'Generate AI preview'}</button></div>}
  {step!==4&&e&&<div className="card mt-4"><div className="overflow-x-auto"><table className="text-sm"><thead><tr>{COLS.map(([l])=><th key={l}>{l}</th>)}</tr></thead><tbody>{e.rows.map(r=><tr key={r.id}>{COLS.map(([l,f])=><td key={l}>{f(r)}</td>)}</tr>)}</tbody></table></div>
   {Object.entries(e.categories).map(([k,c])=><p key={k} className="mt-2">{k}: <b>{money(c.total)}</b></p>)}
   <p className="mt-3 text-sm text-white/50">{e.assumption}. Cladding area: {e.cladding_area} sq ft. Sizes are approximate and rates are samples. Not a quotation.</p></div>}
  <div className="mt-4 flex gap-2"><button onClick={()=>go(3)}>Change materials</button>{step===6&&has&&<a className="btn go" href={`/api/projects/${p.id}/report`}>Download PDF</a>}</div></div>
}
