export default function Versions({p,update}){
 const add=()=>{const n='Design '+(Object.keys(p.designs).length+1);update({designs:{...p.designs,[n]:{...p.designs[p.active]}},active:n})}
 return <div className="my-2 flex gap-2"><select value={p.active} onChange={e=>update({active:e.target.value})}>{Object.keys(p.designs).map(n=><option key={n}>{n}</option>)}</select><button onClick={add}>New design version</button></div>
}
