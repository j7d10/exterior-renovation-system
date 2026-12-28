import {useEffect,useRef,useState} from 'react'
import {Stage,Layer,Image as Photo,Line,Circle,Rect,Text} from 'react-konva'
const OPEN=['Window','Door']
export default function RegionCanvas({p,onPlane,sel,setSel,mode,draft,setDraft,finish,onRef,onBox,movePoints,src}){
 const wrap=useRef(null),[size,setSize]=useState([600,400]),[img,setImg]=useState(null),[box,setBox]=useState(null)
 useEffect(()=>{const o=new ResizeObserver(([e])=>setSize([e.contentRect.width,e.contentRect.height]));o.observe(wrap.current);return()=>o.disconnect()},[])
 useEffect(()=>{const i=new window.Image();i.onload=()=>setImg(i);i.onerror=()=>window.dispatchEvent(new CustomEvent('app-error',{detail:'The photo could not be loaded.'}));i.src=src||p.image},[src,p.image])
 const k=Math.max(.01,Math.min(size[0]/p.width,size[1]/p.height)),px=n=>n/k
 const fit=(x,y)=>[Math.round(Math.max(0,Math.min(p.width,x))),Math.round(Math.max(0,Math.min(p.height,y)))]
 const pos=e=>{const q=e.target.getStage().getRelativePointerPosition();return fit(q.x,q.y)}
 const down=e=>{if(e.target.name()==='vertex')return;const q=pos(e)
  if(mode==='draw'){if(draft.length>2&&Math.hypot(q[0]-draft[0][0],q[1]-draft[0][1])<px(10))return finish();setDraft([...draft,q])}
  if(mode==='auto')setBox([q,q])
  if(mode==='ref'){const d=[...draft,q];d.length===2?onRef(d):setDraft(d)}
  if(mode==='plane'){const d=[...draft,q];d.length===4?onPlane(d):setDraft(d)}}
 const up=()=>{if(!box)return;const [a,b]=box;setBox(null);onBox({x0:a[0],y0:a[1],x1:b[0],y1:b[1]})}
 const ordered=[...p.regions].sort((a,b)=>OPEN.includes(a.type)-OPEN.includes(b.type))
 const current=p.regions.find(r=>r.id===sel)
 return <div ref={wrap} className="relative h-full w-full overflow-hidden" style={{touchAction:'none',cursor:mode==='select'?'default':'crosshair'}}>
  <div className="absolute inset-0 flex items-center justify-center"><Stage width={p.width*k} height={p.height*k} scaleX={k} scaleY={k} onPointerDown={down} onPointerMove={e=>box&&setBox([box[0],pos(e)])} onPointerUp={up}><Layer>
   {img&&<Photo image={img} width={p.width} height={p.height}/>}
   {ordered.map(r=><Line key={r.id} points={r.points.flat()} closed fill={src?'#0000':r.id===sel?'#ff443855':'#9d97ff44'} stroke={r.id===sel?'#ff4438':src?'#ffffff66':'#9d97ff'} strokeWidth={px(2)} onPointerDown={()=>mode==='select'&&setSel(r.id)}/>)}
   {p.regions.map(r=><Text key={r.id} x={r.points[0][0]} y={r.points[0][1]} text={r.id} fill="#fff" fontStyle="bold" fontSize={px(14)} listening={false}/>)}
   <Line points={draft.flat()} stroke="#fff" strokeWidth={px(2)} listening={false}/>
   {draft.map((q,i)=><Circle key={i} x={q[0]} y={q[1]} radius={px(4)} fill="#fff" listening={false}/>)}
   {!src&&(p.planes?.length?p.planes:p.plane?[p.plane]:[]).map((q,i)=><Line key={i} points={q.points.flat()} closed stroke="#1fa463" strokeWidth={px(2)} dash={[px(8),px(6)]} listening={false}/>)}
   {p.reference&&<Line points={p.reference.points.flat()} stroke="#ffd84d" strokeWidth={px(3)} listening={false}/>}
   {box&&<Rect x={box[0][0]} y={box[0][1]} width={box[1][0]-box[0][0]} height={box[1][1]-box[0][1]} stroke="#fff" strokeWidth={px(2)}/>}
   {movePoints&&mode==='select'&&current?.points.map((q,i)=><Circle key={`${sel}-${i}-${q}`} name="vertex" draggable x={q[0]} y={q[1]} radius={px(7)} fill="#ff4438" stroke="#fff" strokeWidth={px(2)}
     onDragEnd={e=>movePoints(current.points.map((o,j)=>j===i?fit(e.target.x(),e.target.y()):o))}/>)}
  </Layer></Stage></div></div>
}
