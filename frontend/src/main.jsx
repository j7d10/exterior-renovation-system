import {useEffect,useRef,useState} from 'react'
import {createRoot} from 'react-dom/client'
import {api} from './services/api'
import Dashboard from './pages/Dashboard'
import Upload from './pages/Upload'
import Studio from './pages/Studio'
import Results from './pages/Results'
import Photos from './components/Photos'
import Popup,{Boundary} from './components/Popup'
import {notify} from './services/notify'
import Gate from './components/Gate'
import './index.css'
const STEPS=['Projects','Upload','Sections','Materials','Preview','Estimate','Report']
function App(){
 const [p,setP]=useState(null),[step,setStep]=useState(0),[busy,setBusy]=useState(0),[data,setData]=useState({})
 const ref=useRef(null),queue=useRef(Promise.resolve())
 const setMsg=t=>t&&notify(t)
 const run=async fn=>{setBusy(n=>n+1);try{setMsg('');await fn();return true}catch(e){if(!e.isAxiosError)notify('Something went wrong: '+e.message);return false}finally{setBusy(n=>n-1)}}
 const load=q=>{ref.current=q;setP(q)}
 const go=n=>{if(n>1&&!p?.image)return setMsg('Upload or open a project first.');setMsg('');setStep(n)}
 const update=(patch,id)=>queue.current=queue.current.then(()=>run(async()=>{if(id&&ref.current?.id!==id)return;load((await api.put(`/projects/${ref.current.id}`,{...ref.current,...patch})).data)}))
 const swap=q=>{setData({});load(q)}
 const open=q=>{setData({});load(q);setMsg(q.warnings?.join(' ')||'');setStep(q.image?2:1)}
 useEffect(()=>{if(!p?.image)return;let stale=false
  ;(async()=>{try{const url=`/projects/${p.id}`,est=(await api.post(url+'/estimation')).data;let after,ai
    if(Object.keys(p.designs[p.active]).length){const d=(await api.post(url+'/redesign')).data,t='?'+Date.now();after=d.redesigned+t;ai=d.ai&&d.ai+t}
    if(!stale)setData({est,after,ai})}catch{/* popup already shown */}})()
  return()=>{stale=true}},[p])
 const props={p,update,run,step,go,open,setMsg}
 return <div className="flex min-h-dvh flex-col md:h-dvh md:flex-row md:overflow-hidden">
  <aside className="flex shrink-0 items-center gap-1 overflow-x-auto bg-ink p-3 text-white md:w-52 md:flex-col md:items-stretch">
   <b className="mr-3 whitespace-nowrap text-lg md:mb-5 md:px-2"><span className="text-accent">▲</span> Facade Theory</b>
   {STEPS.map((s,i)=><button key={s} disabled={i>1&&!p?.image} onClick={()=>go(i)} className={`flex items-center gap-3 whitespace-nowrap border-transparent text-left ${i===step?'bg-accent text-white':'bg-transparent text-white/70'}`}><span className="text-xs opacity-60">{i+1}</span>{s}</button>)}
  </aside>
  <div className="flex min-h-0 min-w-0 flex-1 flex-col">
   <header className="flex min-h-14 flex-wrap items-center gap-3 border-b border-line bg-white px-4 py-2">
    <h2>{STEPS[step]}</h2>{p&&step>0&&<span className="max-w-32 truncate text-muted">{p.name}</span>}{p?.image&&step>1&&<Photos p={p} open={open} swap={swap} run={run} total={data.est?.grand_total}/>}
    <div className="ml-auto flex items-center gap-3">
     <span className="text-xs text-muted">{busy?'Saving…':''}</span>
     {step>1&&data.est&&<span className="rounded-full bg-ink px-3 py-1 text-white">Total <b>₹{data.est.grand_total.toLocaleString('en-IN')}</b></span>}
     {step>1&&<button onClick={()=>go(step-1)}>Back</button>}
     {step>1&&step<6&&<button className="go" onClick={()=>go(step+1)}>Next: {STEPS[step+1]}</button>}
    </div></header>
   <main className="min-h-0 flex-1 overflow-auto p-4">
    {step===0&&<Dashboard {...props} fresh={()=>{load(null);setData({});setStep(1)}} forget={id=>{if(p?.id===id){load(null);setData({})}}}/>}
    {step===1&&<Upload {...props}/>}
    {(step===2||step===3)&&<Studio key={p.id} {...props} live={data.after}/>}
    {step>3&&<Results key={p.id} {...props} data={data} setData={setData}/>}
   </main></div>
 </div>
}
createRoot(document.getElementById('root')).render(<Boundary><Popup/><Gate><App/></Gate></Boundary>)
