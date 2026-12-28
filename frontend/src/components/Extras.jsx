import {useEffect,useState} from 'react'
import {api} from '../services/api'
const tried=new Set()
export default function Extras({p,update,run}){
 const [busy,setBusy]=useState(false)
 const detect=async()=>{setBusy(true);await run(async()=>{const {data}=await api.post(`/projects/${p.id}/detect`);const latest=(await api.get(`/projects/${p.id}`)).data;const n=Math.max(0,...latest.regions.map(r=>+r.id.slice(1)))
   await update({regions:[...latest.regions.filter(r=>r.source!=='AI-detected'),...data.map((d,i)=>({...d,id:'R'+(n+i+1),source:'AI-detected'}))]},p.id)});setBusy(false)}
 useEffect(()=>{if(p.status==='draft'&&!p.regions.length&&!tried.has(p.id)){tried.add(p.id);detect()}},[p.id])
 return <div className="mb-3 flex flex-col gap-2">
  <label className="text-sm">Project name<input className="w-full" key={p.name} defaultValue={p.name} onBlur={e=>e.target.value.trim()&&e.target.value!==p.name&&update({name:e.target.value})}/></label>
  <button className="go" disabled={busy} onClick={detect}>{busy?'Detecting sections…':'Auto-detect sections'}</button></div>
}
