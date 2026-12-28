import {Component,useEffect,useState} from 'react'
import {api} from '../services/api'
import {notify} from '../services/notify'
export class Boundary extends Component{
 state={bad:false}
 static getDerivedStateFromError(){return {bad:true}}
 render(){return this.state.bad?<div className="card mx-auto mt-24 max-w-sm"><h2 className="text-accent">Error</h2><p className="my-3">This screen crashed. Reload to continue. Saved work is safe.</p><button className="go" onClick={()=>location.reload()}>Reload</button></div>:this.props.children}
}
export default function Popup(){
 const [text,setText]=useState('')
 useEffect(()=>{
  const show=e=>setText(e.detail)
  const crash=e=>{if(e.target?.tagName==='IMG')notify('An image could not be loaded.');else if(e.message)notify('Something went wrong: '+e.message)}
  const reject=e=>{if(!e.reason?.isAxiosError)notify('Something went wrong: '+(e.reason?.message||e.reason))}
  const download=async e=>{const a=e.target.closest?.('a[href^="/api/"]');if(!a)return;e.preventDefault()
   try{const r=await api.get(a.getAttribute('href').slice(4),{responseType:'blob'});const l=document.createElement('a');l.href=URL.createObjectURL(r.data);l.download='renovation_report.pdf';l.click()}catch{/* popup already shown */}}
  const on=[['app-error',show],['error',crash,true],['unhandledrejection',reject],['click',download]]
  on.forEach(([n,f,c])=>window.addEventListener(n,f,c))
  return()=>on.forEach(([n,f,c])=>window.removeEventListener(n,f,c))},[])
 if(!text)return null
 const close=()=>{setText('');if(text==='Please log in.')location.reload()}
 return <div role="alertdialog" aria-label="Message" className="fixed inset-0 z-50 grid place-items-center bg-black/50 p-4"><div className="card w-full max-w-sm">
  <h2 className="text-accent">{/appears|may be blurred/.test(text)?'Warning':'Error'}</h2><p className="my-3">{text}</p><button autoFocus className="go w-full" onClick={close}>OK</button></div></div>
}
