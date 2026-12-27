import React,{useState} from 'react'
import {createRoot} from 'react-dom/client'
import {api} from './services/api'
import Dashboard from './pages/Dashboard'
import Upload from './pages/Upload'
import Studio from './pages/Studio'
import Results from './pages/Results'
import Gate from './components/Gate'
import './index.css'
import logo from './assets/logo.svg'
const STEPS=['Projects','Upload','Regions','Materials','Preview','Estimate','Report']
function App(){
 const [p,setP]=useState(null),[step,setStep]=useState(0),[msg,setMsg]=useState('')
 const run=async fn=>{try{setMsg('');await fn();return true}catch(e){const d=e.response?.data?.detail;setMsg(typeof d==='string'?d:'Request failed. Check your values and that the backend is running.');return false}}
 const go=n=>{if(n>1&&!p?.image)return setMsg('Upload or open a project first.');setMsg('');setStep(n)}
 const update=patch=>run(async()=>setP((await api.put(`/projects/${p.id}`,{...p,...patch})).data))
 const open=(q)=>{setP(q);setMsg(q.warnings?.join(' ')||'');setStep(q.image?2:1)}
 const props={p,update,run,step,go,open,setMsg}
 return <div className="px-[5vw] pb-16">
  <header className="sticky top-0 z-10 -mx-[5vw] flex flex-wrap items-center gap-1 border-b border-white/10 bg-[#08080b]/90 px-[5vw] py-3 backdrop-blur">
   <b className="mr-auto text-xl tracking-tight"><img src={logo} alt="" className="mr-2 inline h-5"/>Facade<span className="text-white/40">Theory</span></b>
   {STEPS.map((s,i)=><button key={s} className={i===step?'go':'text-white/60'} onClick={()=>go(i)}><span className="mr-1 text-xs opacity-50">{i+1}</span>{s}</button>)}</header>
  <p role="status" className="min-h-6 text-red-300">{msg}</p>
  {step===0&&<Dashboard {...props} fresh={()=>{setP(null);setStep(1)}} forget={id=>{if(p?.id===id)setP(null)}}/>}
  {step===1&&<Upload {...props}/>}
  {(step===2||step===3)&&<Studio key={p.id} {...props}/>}
  {step>3&&<Results key={p.id} {...props}/>}
 </div>
}
createRoot(document.getElementById('root')).render(<Gate><App/></Gate>)
