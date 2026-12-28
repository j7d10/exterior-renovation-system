import axios from 'axios'
import {notify} from './notify'
export const api=axios.create({baseURL:'/api',timeout:300000})
api.interceptors.response.use(r=>r,async e=>{
 const url=e.config?.url||'',status=e.response?.status
 let data=e.response?.data
 if(data instanceof Blob){try{data=JSON.parse(await data.text())}catch{data=null}}
 if(!(url==='/auth/me'&&status===401)){
  const d=data?.detail
  notify(typeof d==='string'?d:!e.response?'Cannot reach the server. Check your internet and that the backend is running.':status>=500?'The server is not responding. Check that the backend is running.':'That request could not be completed. Check your input.')
 }
 return Promise.reject(e)})
