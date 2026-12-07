import {useEffect,useMemo,useRef,useState} from 'react';import L from 'leaflet';import 'leaflet/dist/leaflet.css';
import {useS} from '../store';import {DAYS} from '../seed';import {Empty} from '../ui';import {CAT,jstDate,md,wd,mapUrl} from '../utils';
export default function MapPage(){const{s}=useS();const t=jstDate();
const[day,setDay]=useState(DAYS.some(d=>d.d===t)?t:DAYS[0].d);const el=useRef<HTMLDivElement>(null);const mref=useRef<L.Map|null>(null);const[tiles,setTiles]=useState(true);
const pts=useMemo(()=>s.events.filter(e=>e.date===day&&!e.alt&&e.ll).sort((a,b)=>a.time.localeCompare(b.time)),[s.events,day]);
useEffect(()=>{if(!el.current)return;const m=L.map(el.current).setView([35.5,136.5],7);
const tl=L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'© OpenStreetMap'}).addTo(m);tl.on('tileerror',()=>setTiles(false));tl.on('tileload',()=>setTiles(true));
mref.current=m;return()=>{m.remove();mref.current=null;};},[]);
useEffect(()=>{const m=mref.current;if(!m)return;const g=L.layerGroup().addTo(m);const ll=pts.map(p=>p.ll as [number,number]);
if(ll.length>1)L.polyline(ll,{color:'#2F6F5E',weight:4,dashArray:'9 8'}).addTo(g);
pts.forEach((p,i)=>L.marker(p.ll as [number,number],{icon:L.divIcon({className:'pin',html:`<span>${i+1}</span>`,iconSize:[28,28]})}).addTo(g).bindPopup(`${p.time} ${p.title}`));
if(ll.length)m.fitBounds(L.latLngBounds(ll),{padding:[30,30],maxZoom:15});return()=>{g.remove();};},[pts]);
const uniq=pts.map(p=>p.ll!.join(',')).filter((v,i,a)=>v!==a[i-1]);
const gm=uniq.length>1?'https://www.google.com/maps/dir/?api=1&origin='+uniq[0]+'&destination='+uniq[uniq.length-1]+(uniq.length>2?'&waypoints='+uniq.slice(1,-1).slice(0,9).join('|'):'')+'&travelmode=transit':'';
return <div><h1 className="text-2xl font-bold mb-3">地圖</h1>
<div className="flex gap-2 overflow-x-auto pb-2">{DAYS.map(d=><button key={d.d} onClick={()=>setDay(d.d)} className={'shrink-0 rounded-2xl px-3 py-2 text-center '+(day===d.d?'btn':'card')} style={{marginBottom:0}}><div className="font-bold">{md(d.d)}({wd(d.d)})</div><div className="text-xs">{d.city}</div></button>)}</div>
<div className="card mt-2" style={{padding:6}}><div ref={el} style={{height:320,borderRadius:18,isolation:'isolate'}}/></div>
<p className="sub mb-2">虛線是各點依時間連接的示意路線，不是實際道路；座標為概略位置，實際導航請用下方按鈕。{!tiles&&'（目前無法載入底圖，可能離線，路線與標記仍可看）'}</p>
{gm&&<a className="btn w-full inline-flex items-center justify-center mb-3" href={gm} target="_blank" rel="noreferrer">在 Google 地圖開啟當日路線</a>}
{pts.length===0&&<Empty t="這天沒有可標示的地點"/>}
{pts.map((p,i)=><div key={p.id} className="card flex justify-between items-center gap-2"><div className="flex gap-2 items-center"><span className="pinnum">{i+1}</span><div><b>{p.title}</b><div className="sub">{p.time}・{CAT[p.cat]}</div></div></div>
<a className="btn2 inline-flex items-center" href={mapUrl(p.title)} target="_blank" rel="noreferrer">導航</a></div>)}</div>;}
