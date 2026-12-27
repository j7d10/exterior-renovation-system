import {useState} from 'react'
import {useDropzone} from 'react-dropzone'
import {api} from '../services/api'
export default function Upload({run,open,setMsg}){
 const [file,setFile]=useState(null),[url,setUrl]=useState(''),[name,setName]=useState(''),[busy,setBusy]=useState(false),[done,setDone]=useState(null)
 const {getRootProps,getInputProps}=useDropzone({accept:{'image/jpeg':[],'image/png':[]},maxSize:10485760,multiple:false,
  onDrop:(ok,bad)=>{if(bad.length)return setMsg('Choose one JPG or PNG under 10 MB.');setMsg('');setDone(null);setFile(ok[0]);setUrl(URL.createObjectURL(ok[0]))}})
 const send=async()=>{if(!file)return setMsg('Choose an image first.');const f=new FormData();f.append('file',file);f.append('name',name);setBusy(true);await run(async()=>setDone((await api.post('/projects/upload',f)).data));setBusy(false)}
 return <div className="card mx-auto max-w-2xl"><h2>Upload house photo</h2><p className="text-white/60">Upload a clear photo of the front of your house. JPG, JPEG or PNG, up to 10 MB, at least 600 × 400.</p>
  <input className="my-3 w-full" placeholder="Project name" value={name} onChange={e=>setName(e.target.value)}/>
  <div {...getRootProps()} className="cursor-pointer rounded-xl border-2 border-dashed border-white/20 p-10 text-center"><input {...getInputProps()}/>Drag a photo here, or click to choose</div>
  {url&&<img src={url} alt="Selected" className="my-3 max-h-80"/>}
  {done&&<div role="status" className="my-3 text-green-400"><p>Image uploaded successfully ({done.width} × {done.height}).</p>
   {done.warnings.length?done.warnings.map(x=><p key={x} className="text-amber-300">{x} You can continue or replace it.</p>):<p>Quality check passed: brightness and sharpness look fine.</p>}</div>}
  <div className="mt-3 flex gap-2"><button onClick={()=>{setFile(null);setUrl('');setDone(null)}}>Remove image</button>
   {done?<button className="go" onClick={()=>open(done)}>Continue</button>:<button className="go" disabled={busy} onClick={send}>{busy?'Checking…':'Upload and check'}</button>}</div></div>
}
