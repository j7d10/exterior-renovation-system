import {useEffect,useState} from 'react'
import {api} from '../services/api'
export default function Gate({children}){
 const [user,setUser]=useState(undefined),[f,setF]=useState({username:'',password:''}),[msg,setMsg]=useState('')
 useEffect(()=>{api.get('/auth/me').then(r=>setUser(r.data.username)).catch(()=>setUser(null))},[])
 const send=async kind=>{try{setMsg('');setUser((await api.post('/auth/'+kind,f)).data.username)}catch(e){const d=e.response?.data?.detail;setMsg(typeof d==='string'?d:'Username: 3+ letters or numbers. Password: 8+ characters.')}}
 if(user===undefined)return null
 if(user)return <>{children}<button className="fixed bottom-3 right-3" onClick={async()=>{await api.post('/auth/logout');location.reload()}}>Log out {user}</button></>
 return <div className="card mx-auto mt-24 flex max-w-sm flex-col gap-3"><h2>Facade Theory</h2>
  {['username','password'].map(k=><input key={k} type={k==='password'?k:'text'} placeholder={k} aria-label={k} value={f[k]} onChange={e=>setF({...f,[k]:e.target.value})}/>)}
  <button className="go" onClick={()=>send('login')}>Log in</button><button onClick={()=>send('register')}>Create account</button><p role="alert" className="text-red-300">{msg}</p></div>
}
