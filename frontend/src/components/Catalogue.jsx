import {useEffect,useState} from 'react'
import {api} from '../services/api'
const EMPTY={name:'',category:'Paint',unit:'sq ft',coverage:1,rate:0,labour:0,wastage:10,coats:1,color:'#b0a18f',description:''}
const NUMS=['coverage','rate','labour','wastage','coats']
export default function Catalogue({mats,reload}){
 const [admin,setAdmin]=useState(false),[f,setF]=useState(null),[msg,setMsg]=useState('')
 useEffect(()=>{api.get('/auth/me').then(r=>setAdmin(r.data.admin)).catch(()=>{})},[])
 if(!admin)return null
 const field=(k,type)=><label key={k} className="text-xs text-muted">{k}<input type={type} step="any" min="0" className="mt-1 w-full" value={f[k]} onChange={e=>setF({...f,[k]:e.target.value})}/></label>
 const close=()=>{setF(null);setMsg('')}
 const save=async()=>{try{const body={...f,...Object.fromEntries(NUMS.map(k=>[k,+f[k]]))};await (f.id?api.put(`/materials/${f.id}`,body):api.post('/materials',body));await reload();close()}catch{setMsg('Check the values. Name and category are required, coverage and coats must be above 0, and rates cannot be negative.')}}
 return <><button className="my-2 w-full" onClick={()=>setF(EMPTY)}>Manage catalogue (admin)</button>
  {f&&<div className="fixed inset-0 z-40 grid place-items-center bg-black/50 p-4"><div className="card flex max-h-full w-full max-w-lg flex-col gap-3 overflow-y-auto">
   <h2>{f.id?'Edit material':'New material'}</h2>
   <select value={f.id||''} onChange={e=>setF(mats.find(m=>m.id===e.target.value)||EMPTY)}><option value="">+ New material</option>{mats.map(m=><option key={m.id} value={m.id}>{m.name}</option>)}</select>
   <div className="grid grid-cols-2 gap-2">{field('name','text')}{field('category','text')}
    <label className="text-xs text-muted">unit<select className="mt-1 w-full" value={f.unit} onChange={e=>setF({...f,unit:e.target.value})}>{['sq ft','litre','running ft'].map(x=><option key={x}>{x}</option>)}</select></label>
    {NUMS.map(k=>field(k,'number'))}{field('color','color')}<div className="col-span-2">{field('description','text')}</div></div>
   <p className="text-xs text-muted">New prices apply to new selections. Saved designs keep their rates.</p>
   <div className="flex gap-2"><button className="go" onClick={save}>Save</button><button onClick={close}>Close</button></div></div></div>}</>
}
