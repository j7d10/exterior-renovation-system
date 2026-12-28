import {useState} from 'react'
import {api} from '../services/api'
import Versions from '../components/Versions'
const money=n=>n==null?'-':'₹'+n.toLocaleString('en-IN',{maximumFractionDigits:2})
const COLS=[['Section',r=>`${r.id} ${r.section}`],['Material',r=>r.material||'-'],['Area / length',r=>`${r.amount} ${r.unit}`],['Total',r=>money(r.total)],['Quantity',r=>r.qty_final==null?'-':`${r.qty_final} ${r.qty_unit}`],['Material rate',r=>money(r.rate)],['Material cost',r=>money(r.material_cost)],['Labour rate',r=>money(r.labour_rate)],['Labour cost',r=>money(r.labour_cost)],['Coverage',r=>r.coverage??'-'],['Wastage',r=>r.wastage==null?'-':r.wastage+'%'],['Base qty',r=>r.qty_base??'-'],['Waste qty',r=>r.qty_waste??'-'],['Method',r=>r.method]]
export default function Results({p,data,setData,update,run,step,go}){
 const [side,setSide]=useState(false),[pos,setPos]=useState(50),[busy,setBusy]=useState(false)
 const {est,after,ai}=data,shown=ai||after,chosen=Object.entries(p.designs[p.active])
 const sum=k=>Object.values(est?.categories||{}).reduce((t,c)=>t+c[k],0)
 const makeAI=async()=>{setBusy(true);await run(async()=>{const u=(await api.post(`/projects/${p.id}/ai`,null,{params:{fresh:!!ai}})).data.url+'?'+Date.now();setData(d=>({...d,ai:u}))});setBusy(false)}
 const cards=<div className="grid grid-cols-2 gap-3 xl:grid-cols-4">{[['Grand total',money(est?.grand_total)],['Materials',money(sum('material'))],['Labour',money(sum('labour'))],['Surface area',(est?.total_area??0)+' sq ft']].map(([l,v])=><div key={l} className="card"><p className="text-xs text-muted">{l}</p><b className="text-2xl">{v}</b></div>)}</div>
 const table=<div className="card min-h-60 flex-1 overflow-auto p-0"><table><thead><tr>{COLS.map(([l])=><th key={l}>{l}</th>)}</tr></thead><tbody>{est?.rows.map(r=><tr key={r.id}>{COLS.map(([l,f])=><td key={l}>{f(r)}</td>)}</tr>)}</tbody></table></div>
 const totals=<div className="flex flex-wrap gap-2">{Object.entries(est?.categories||{}).map(([k,c])=><span key={k} className="rounded-full border border-line bg-white px-3 py-1">{k} <b>{money(c.total)}</b></span>)}</div>
 const note=<p className="text-xs text-muted">{est?.assumption}. Cladding area {est?.cladding_area} sq ft. Approximate sizes and sample rates, not a quotation.</p>
 const list=<ul>{chosen.map(([id,m])=><li key={id} className="flex justify-between gap-2 border-b border-line py-1"><span>{id} {p.regions.find(r=>r.id===id)?.type}</span><b><span className="mr-1 inline-block h-3 w-3 rounded-full border border-line" style={{background:m.color}}/>{m.name}</b></li>)}</ul>
 if(step===5)return <div className="flex h-full min-h-0 flex-col gap-3">{cards}<div className="flex flex-wrap items-center gap-3"><Versions p={p} update={update}/>{totals}</div>{table}{note}</div>
 if(step===6)return <div className="grid h-full min-h-0 gap-4 lg:grid-cols-[21rem_minmax(0,1fr)]">
  <aside className="card flex min-h-0 flex-col gap-3 overflow-y-auto"><div><h2>{p.name}</h2><p className="text-muted">{p.created} · {p.active} · {p.regions.length} sections</p></div>
   {chosen.length?<><a className="btn go text-center" href={`/api/projects/${p.id}/report`}>Download PDF</a><a className="btn text-center" href={`/api/projects/${p.id}/report-all`}>Download all photos</a></>:<p>Apply a material first.</p>}
   <div className="grid grid-cols-2 gap-2"><img src={p.image} alt="Original"/>{shown&&<img src={shown} alt="Redesign"/>}</div>{list}</aside>
  <section className="flex min-h-0 flex-col gap-3">{cards}{table}{totals}{note}</section></div>
 const tall='max-h-[calc(100dvh-10rem)] max-w-full'
 return <div className="grid h-full min-h-0 gap-4 lg:grid-cols-[minmax(0,1fr)_21rem]">
  <section className="flex min-h-0 items-center justify-center rounded-2xl bg-ink p-3">
   {side&&shown?<div className="grid w-full grid-cols-2 gap-3">{[[p.image,'Before'],[shown,'After']].map(([s,l])=><figure key={l}><img src={s} alt={l} className={tall+' w-full object-contain'}/><figcaption className="text-center text-white">{l}</figcaption></figure>)}</div>
   :<div className="relative w-fit max-w-full"><img src={p.image} alt="Original" className={tall}/>{shown&&<><img src={shown} alt="Redesign" className="absolute inset-0 h-full w-full" style={{clipPath:`inset(0 0 0 ${pos}%)`}}/><div className="absolute inset-y-0 w-0.5 bg-white" style={{left:pos+'%'}}/>
     <input type="range" aria-label="Compare before and after" value={pos} onChange={e=>setPos(+e.target.value)} className="absolute inset-0 h-full w-full cursor-ew-resize p-0 opacity-0"/></>}</div>}
  </section>
  <aside className="card flex min-h-0 flex-col gap-3 overflow-y-auto">
   <button className="go" disabled={!chosen.length||busy} onClick={makeAI}>{busy?'Generating, please wait…':ai?'Regenerate AI preview':'Generate AI preview'}</button>
   <button onClick={()=>setSide(!side)}>{side?'Slider view':'Side by side'}</button><Versions p={p} update={update}/>
   <p className="text-xs text-muted">{chosen.length?`Showing: ${ai?'AI-generated concept':'material overlay'}.`:'Apply a material first.'}</p>
   <h2>Selected materials</h2>{list}<button onClick={()=>go(3)}>Change materials</button></aside></div>
}
