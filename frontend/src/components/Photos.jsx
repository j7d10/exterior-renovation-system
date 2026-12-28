import {useEffect,useState} from 'react'
import {api} from '../services/api'
export default function Photos({p,open,swap,run,total}){
 const [list,setList]=useState([])
 useEffect(()=>{api.get(`/projects/${p.id}/group`).then(r=>setList(r.data)).catch(()=>{})},[p.id,total])
 const show=id=>run(async()=>swap((await api.get(`/projects/${id}`)).data))
 const add=e=>{const file=e.target.files[0];e.target.value='';file&&run(async()=>{const f=new FormData();f.append('file',file);open((await api.post(`/projects/${p.id}/photos`,f)).data)})}
 return <div className="flex items-center gap-2">
  <select aria-label="Photo" value={p.id} onChange={e=>show(e.target.value)}>{list.map(x=><option key={x.id} value={x.id}>{x.label}</option>)}</select>
  <label className="btn whitespace-nowrap">+ Photo<input type="file" accept=".jpg,.jpeg,.png" className="hidden" onChange={add}/></label>
  {list.length>1&&<span className="whitespace-nowrap text-xs text-muted">All <b>₹{list.reduce((t,x)=>t+x.total,0).toLocaleString('en-IN')}</b></span>}
 </div>
}
