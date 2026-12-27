import {useState} from 'react'
import {api} from '../services/api'
export default function Extras({p,update,run}){
 const [busy,setBusy]=useState(false)
 const work=async fn=>{setBusy(true);await run(fn);setBusy(false)}
 const detect=()=>work(async()=>{const {data}=await api.post(`/projects/${p.id}/detect`);const n=Math.max(0,...p.regions.map(r=>+r.id.slice(1)));await update({regions:[...p.regions.filter(r=>r.source!=='AI-detected'),...data.map((d,i)=>({...d,id:'R'+(n+i+1),source:'AI-detected'}))]})})
 const add=file=>file&&work(async()=>{const f=new FormData();f.append('file',file);await api.post(`/projects/${p.id}/photos`,f);await update({})})
 return <div className="my-3 flex flex-col gap-2">
  <label className="text-sm">Project name<input className="w-full" key={p.name} defaultValue={p.name} onBlur={e=>e.target.value.trim()&&e.target.value!==p.name&&update({name:e.target.value})}/></label>
  <button className="go" disabled={busy} onClick={detect}>{busy?'Working…':'Auto-detect sections'}</button>
  <label className="text-sm">Add another view<input type="file" accept=".jpg,.jpeg,.png" onChange={e=>add(e.target.files[0])}/></label>
  <div className="flex gap-2">{p.views?.map(v=><img key={v} src={v} alt="Extra view" className="h-16"/>)}</div></div>
}
