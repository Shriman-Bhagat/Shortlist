'use client'
import {useEffect,useState,useRef} from 'react'
import {Radar,Bookmark,CheckCircle2,Bell,Search,SlidersHorizontal,CalendarDays,MapPin,X,BriefcaseBusiness,Trophy,GraduationCap,EyeOff,RefreshCw,Clock3,ChevronDown} from 'lucide-react'
type Row={cashINR?:number,hiring?:boolean,expires?:string,title:string,org:string,url:string,location:string,kind:string,benefit:string,details:string,deadline:string|null,status:string,added:number,seen:number}
const icons=[Radar,Bookmark,CheckCircle2,EyeOff],tabs=['Discover','Saved','Applied','Hidden'],types=['All','Hackathon','Internship','Job']
const day=86400000
const date=(d:number)=>new Date(d).toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric',timeZone:'Asia/Kolkata'})
const defaults={minimum:60000,hiring:true,events:true,jobs:true,interns:true,include:'',exclude:'',alerts:true}
const flags={events:'Hackathons, ideathons and competitions',hiring:'Accept hiring pathways even below the prize minimum',interns:'Internships',jobs:'Entry-level jobs',alerts:'Weekly digest when matches exist'}
const local=typeof window!=='undefined' && !!document.querySelector('meta[name=standalone]')
export default function App(){
 const [coverage,C]=useState<any>({}),[running,L]=useState(false)
 const [signal,signalSet]=useState<any>({level:'pending',label:'Checking connection',detail:'Waiting for server response.'})
 const lastScan=useRef(0)
 async function loadHealth(){
 try{
 const r=await fetch('/api/health',{cache:'no-store',signal:AbortSignal.timeout(8000)})
 if(!r.ok)throw Error()
 const data=await r.json()
 if(lastScan.current!==data.lastGood || signal.level==='offline'){
 const refresh=await fetch('/api/feed',{cache:'no-store',signal:AbortSignal.timeout(8000)})
 if(!refresh.ok)throw Error()
 set(await refresh.json());N(Date.now());lastScan.current=data.lastGood
 }
 H(data.message);C(data.coverage);L(data.running);signalSet(data)
 }catch{
 signalSet({level:'offline',label:'Connection lost',detail:'Displayed data may be outdated. Check the laptop, Shortlist and your network. Retrying automatically.'})
 }
 }
 useEffect(()=>{
 const check=()=>{if(!document.hidden)loadHealth()}
 const timer=setInterval(check,running?10000:30000)
 document.addEventListener('visibilitychange',check)
 window.addEventListener('online',check)
 return ()=>{clearInterval(timer);document.removeEventListener('visibilitychange',check);window.removeEventListener('online',check)}
 },[running,signal.level])
 const [rules,R]=useState(defaults),[draft,D]=useState(defaults),[health,H]=useState('')
 async function save(){
 try{const result=await fetch('/api/rules',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(draft)})
 if(!result.ok)throw Error()
 R(await result.json());navigate(0);E(false)}catch{E(true)}
 }
 const [rows,set]=useState<Row[]>([]),[view,V]=useState(0),[filter,F]=useState('All'),[q,Q]=useState(''),[sort,S]=useState('Newest'),[popup,P]=useState<Row|'alerts'|'rules'|null>(null),[error,E]=useState(false),[busy,B]=useState(true),[now,N]=useState(0)
 async function sync(row?:Row,status?:string){
 B(true);E(false)
 try{let res=await fetch('/api/feed',row?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:row.url,status})}:{cache:'no-store'})
 if(!res.ok)throw Error()
 set(await res.json());
 const pref=await fetch('/api/rules',{cache:'no-store'});if(!pref.ok)throw Error()
 R(await pref.json())
 if(local)await loadHealth()
 N(Date.now());P(null)
 }catch{E(true);await loadHealth()}finally{B(false)}
 }
 useEffect(()=>{sync();const timer=setInterval(()=>N(Date.now()),60000);const key=(e:KeyboardEvent)=>{if(e.key==='Escape')P(null)};window.addEventListener('keydown',key);return()=>{clearInterval(timer);window.removeEventListener('keydown',key)}},[])
 const days=(r:Row)=>r.deadline?Math.floor(Date.parse(r.deadline)/day)-Math.floor((now+19800000)/day):Infinity
 function match(r:Row){
 const hay=[r.title,r.org,r.location,r.details,r.benefit].join(' ').toLowerCase()
 const words=(v:string)=>v.toLowerCase().split(',').map(x=>x.trim()).filter(Boolean)
 const include=words(rules.include)
 return (r.kind==='Hackathon'?rules.events&&((r.cashINR||0)>rules.minimum||rules.hiring&&r.hiring):r.kind==='Job'?rules.jobs:rules.interns)&&(!include.length||include.some(x=>hay.includes(x)))&&!words(rules.exclude).some(x=>hay.includes(x))
 }
 const active=rows.filter(r=>match(r)&&days(r)>=0&&(!r.expires||Date.parse(r.expires)>now)&&now-r.seen<8*day&&['Inbox','Saved'].includes(r.status))
 const urgent=active.filter(r=>days(r)<=7).sort((a,b)=>days(a)-days(b))
 const pool=view?rows.filter(r=>r.status===tabs[view]):active
 const shown=pool.filter(r=>(filter==='All'||r.kind===filter)&&[r.title,r.org,r.location,r.benefit,r.details].join(' ').toLowerCase().includes(q.toLowerCase())).sort((a,b)=>sort==='Deadline'?days(a)-days(b):b.added-a.added)
 const last=Math.max(0,...rows.map(r=>r.seen))
 function navigate(i:number){V(i);Q('');F('All');P(null)}
 function actions(r:Row){return <div className="actions"><a href={r.url} target="_blank" rel="noreferrer">Open listing</a><button disabled={busy} onClick={()=>sync(r,r.status==='Applied'?'Inbox':'Applied')}>{r.status==='Applied'?'Undo applied':'Mark applied'}</button><button disabled={busy} onClick={()=>sync(r,r.status==='Hidden'?'Inbox':'Hidden')}>{r.status==='Hidden'?'Restore':'Hide'}</button></div>}
 return <><header><nav><strong><Radar size={29}/>Shortlist</strong><div className="tabs">{tabs.map((t,i)=>{let Icon=icons[i];return <button key={t} className={view===i?'on':''} onClick={()=>navigate(i)}><Icon/>{t}</button>})}</div><button className="bell" aria-label="Notifications" onClick={()=>P('alerts')}><Bell/>{urgent.length>0&&<b/>}</button></nav>
 <section><div className="art"><i/><i/><i/><i/></div><div className="label">PERSONAL RADAR &nbsp; / &nbsp; INDIA</div><h1>{view?tabs[view]+' opportunities':'Opportunity radar'}</h1><div className="stats"><span><b>{active.length}</b> open matches</span><button onClick={()=>P('alerts')}><b>{urgent.length}</b> closing this week</button></div></section></header>
 <main><div className="bar"><label><Search/><input placeholder="Search roles, companies or skills" value={q} onChange={e=>Q(e.target.value)}/></label><button onClick={()=>{D(rules);P('rules')}}><SlidersHorizontal/> Requirements</button><button disabled={busy} aria-label="Refresh feed" onClick={()=>sync()}><RefreshCw/></button></div>
 <div role="status" className={'signal '+signal.level}><b>{signal.label}</b> {signal.detail} {signal.lastGood>0&&<small>Last completed scan · {new Date(signal.lastGood).toLocaleString('en-IN',{timeZone:'Asia/Kolkata'})} IST</small>}</div>
 <div className="line"><div className="filters">{types.map((t,i)=><button key={t} className={filter===t?'chosen':''} onClick={()=>F(t)}>{i?t+'s':'All'} <small>{i?pool.filter(r=>r.kind===t).length:pool.length}</small></button>)}</div><label className="sort"><select aria-label="Sort by" value={sort} onChange={e=>S(e.target.value)}><option>Newest</option><option value="Deadline">Deadline first</option></select><ChevronDown/></label></div>
 {error&&<p role="alert">Couldn’t sync. Check your connection and refresh.</p>}
 <section className="health"><div className="checkrow"><div><b>Source coverage</b><p>{health}</p></div>
 <button className="chosen" disabled={running} onClick={async()=>{try{const r=await fetch('/api/scan',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});if(!r.ok)throw Error();L(true);H('Updating listings…')}catch{E(true)}}}>{running?'Scanning…':'Scan now'}</button></div>
 {coverage.links!=null&&<details><summary>{coverage.links} event links · {coverage.failures} unreadable · {coverage.review.length-coverage.failures} deferred · {coverage.issues.length} source errors</summary>
 <p>{coverage.sources.join(' · ')}</p>{coverage.issues.map((x:string)=><p key={x}>{x}</p>)}
 {coverage.review.length>0&&<><b>Unverified links</b><p>These links need a manual check. A directory entry alone never qualifies for email.</p>
 {coverage.review.map((x:any)=><a key={x.url} href={x.url} target="_blank" rel="noreferrer">{x.title}<small>{x.reason}</small></a>)}</>}</details>}</section> <div className="grid">{shown.map(r=>{const Icon=r.kind==='Hackathon'?Trophy:r.kind==='Job'?BriefcaseBusiness:GraduationCap;return <article key={r.url}><div className="top"><span className={r.kind}><Icon/></span><div><b>{r.org}</b><small>{r.kind}</small></div><button aria-label={r.status==='Saved'?'Unsave':'Save'} disabled={busy} onClick={()=>sync(r,r.status==='Saved'?'Inbox':'Saved')}><Bookmark fill={r.status==='Saved'?'currentColor':'none'}/></button></div>
 <button className="title" onClick={()=>P(r)}>{r.title}</button><div className="meta"><MapPin/>{r.location}</div><div><em>{r.benefit}</em></div><footer><span className={days(r)<=7?'soon':''}><CalendarDays/>{days(r)<0?'Closed':now-r.seen>=8*day?'Recheck listing':r.deadline?date(Date.parse(r.deadline)):'No deadline listed'}</span><button onClick={()=>P(r)}>Details</button></footer></article>})}</div>
 {!shown.length&&<center>{busy?'Loading opportunities…':q||filter!=='All'?'No matches for these filters.':view?'Nothing here yet.':signal.level==='current'?'No current matches.':'No matches shown. Check the scan status above.'}<br/><button onClick={()=>navigate(0)}>Show all opportunities</button></center>}
<p className="foot">{last?'Latest listing check · '+date(last):''}</p></main>
 {popup&&<div className="shade" onClick={()=>P(null)}><aside role="dialog" aria-modal="true" onClick={e=>e.stopPropagation()}><button className="close" aria-label="Close" onClick={()=>P(null)}><X/></button>
 {popup==='alerts'?<><Bell/><h2>Deadline alerts</h2><p>Due within 7 days, including today</p>{urgent.length?urgent.map(r=><button className="due" key={r.url} onClick={()=>P(r)}>{r.title} · {date(Date.parse(r.deadline!))}</button>):<p>No known deadlines in this window.</p>}<hr/>{rules.alerts?'Weekly digest enabled · Monday IST':'Digest disabled'}</>:popup==='rules'?<><SlidersHorizontal/><h2>Requirements</h2><form onSubmit={e=>{e.preventDefault();save()}}>
 <p>All employers · India and eligible remote roles</p>
 <label>Cash prize above ₹ per winning entry<input required type="number" min="0" max="1000000000" value={draft.minimum} onChange={e=>D({...draft,minimum:Number(e.target.value)})}/></label>
 {(Object.keys(flags) as (keyof typeof flags)[]).map(k=><label key={k}><input type="checkbox" checked={draft[k]} onChange={()=>D({...draft,[k]:!draft[k]})}/>{flags[k]}</label>)}
 <label>Include any keyword<input maxLength={500} value={draft.include} placeholder="Leave blank for all" onChange={e=>D({...draft,include:e.target.value})}/></label>
 <label>Exclude keywords<input maxLength={500} value={draft.exclude} placeholder="e.g. sales, marketing" onChange={e=>D({...draft,exclude:e.target.value})}/></label>
 <p>Separate words with commas. Changes filter Discover immediately after saving. New sources are checked on the next scan.</p>
 <div className="actions"><button className="chosen">Save requirements</button><button type="button" onClick={()=>D(defaults)}>Reset defaults</button></div></form></>:<><b>{popup.org} · {popup.kind}</b><h2>{popup.title}</h2><em>{popup.benefit}</em><p>{popup.details}</p><p>{popup.location} · {popup.deadline?'Due '+date(Date.parse(popup.deadline)):'No deadline listed'}</p><p><Clock3/> Checked {date(popup.seen)} · {new URL(popup.url).hostname}</p>{actions(popup)}</>}{error&&<p>Sync failed. Retry.</p>}</aside></div>}</>
}
