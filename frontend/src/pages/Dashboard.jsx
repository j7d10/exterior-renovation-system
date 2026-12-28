import {useEffect,useState} from 'react'
import {api} from '../services/api'
const HOW=[['Upload','Add a clear photo of the front of the house.'],['Design','Mark sections and pick a material for each.'],['Estimate','Compare the look and download the costed report.']]
export default function Dashboard({run,open,fresh,forget}){
 const [list,setList]=useState(null)
 const load=()=>run(async()=>setList((await api.get('/projects')).data))
 useEffect(()=>{load()},[])
 return <div className="grid h-full min-h-0 gap-4 lg:grid-cols-[21rem_minmax(0,1fr)]">
  <section className="flex min-h-0 flex-col gap-4 overflow-y-auto rounded-2xl bg-ink p-6 text-white">
   <h1 className="text-3xl font-black leading-tight tracking-tight">Renovate on screen before you spend a rupee.</h1>
   {HOW.map(([t,d],i)=><div key={t} className="flex gap-3"><b className="text-accent">0{i+1}</b><p><b className="block">{t}</b><span className="text-white/60">{d}</span></p></div>)}
   <button className="go mt-auto py-3" onClick={fresh}>Create new project</button></section>
  <section className="min-h-0 overflow-y-auto"><h2 className="mb-3">Your projects</h2>
   {list?.length===0&&<div className="card text-muted">No projects yet. Create your first one.</div>}
   <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">{list?.map(x=><article key={x.id} className="card p-3">
    {x.image?<img src={x.image} alt="" className="mb-2 h-36 w-full object-cover"/>:<div className="mb-2 grid h-36 place-items-center rounded-lg bg-paper text-muted">No photo</div>}
    <b>{x.name}</b><p className="mb-2 text-xs text-muted">{x.created} · {x.status}</p>
    <div className="flex gap-2"><button className="go" onClick={()=>run(async()=>open((await api.get(`/projects/${x.id}`)).data))}>Open</button>
    <button onClick={()=>window.confirm('Delete this project?')&&run(async()=>{await api.delete(`/projects/${x.id}`);forget(x.id);await load()})}>Delete</button></div></article>)}</div>
  </section></div>
}
