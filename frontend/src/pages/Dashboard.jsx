import {useEffect,useState} from 'react'
import {api} from '../services/api'

const HOW=[
 ['Upload','Add a clear, straight-on photo of the house.'],
 ['Design','Mark walls, pillars and railings, then pick materials.'],
 ['Estimate','Preview the look and download a costed PDF report.']
]

export default function Dashboard({run,open,fresh,forget}){
 const [list,setList]=useState([])

 const load=()=>run(async()=>setList((await api.get('/projects')).data))

 useEffect(()=>{load()},[])

 return <div>
  <section className="py-16 md:py-24">
   <h1 className="max-w-3xl text-5xl font-black leading-none tracking-tighter md:text-7xl">
    Renovate on screen before you spend a rupee.
   </h1>
   <p className="my-6 max-w-xl text-lg text-white/60">
    Visualise new exterior materials on your own house and get quantities and costs in one report.
   </p>
   <button className="go !px-6 !py-3" onClick={fresh}>Start a new project</button>
  </section>

  <div className="grid gap-4 md:grid-cols-3">
   {HOW.map(([t,d],i)=>(
    <div key={t} className="card">
     <span className="text-red-400">0{i+1}</span>
     <h3 className="font-bold">{t}</h3>
     <p className="text-white/60">{d}</p>
    </div>
   ))}
  </div>

  <h2 className="!mt-12">Your projects</h2>

  {!list.length&&<p className="card text-white/60">No projects yet. Start one above.</p>}

  <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
   {list.map(x=>(
    <div key={x.id} className="card">
     {x.image&&<img src={x.image} alt="" className="mb-3 h-44 w-full object-cover"/>}
     <b>{x.name}</b>
     <p className="mb-3 text-sm text-white/50">{x.created} · {x.status}</p>

     <div className="flex gap-2">
      <button className="go" onClick={()=>run(async()=>open((await api.get(`/projects/${x.id}`)).data))}>Open</button>

      <button onClick={()=>window.confirm('Delete this project?')&&run(async()=>{
       await api.delete(`/projects/${x.id}`)
       forget(x.id)
       await load()
      })}>Delete</button>
     </div>
    </div>
   ))}
  </div>
 </div>
}
