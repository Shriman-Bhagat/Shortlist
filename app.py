"""One private server, one scheduler. Uses Python 3.11+ standard library."""
import base64, hashlib, hmac, json, os, secrets, smtplib, sqlite3, ssl, threading, time
from contextlib import contextmanager
from pathlib import Path
from email.message import EmailMessage
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from scanner import now,collect,domains
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
env=os.environ
if Path('.env').exists():
    for line in Path('.env').read_text(encoding='utf-8-sig').splitlines():
        if '=' in line and not line.lstrip().startswith('#'):
            k,v=line.split('=',1)
            env.setdefault(k.strip(),v.strip())
folder=Path(env.get('DATA_DIR','data'))
folder.mkdir(parents=True,exist_ok=True)
defaults=dict(minimum=60000,hiring=True,events=True,jobs=True,interns=True,include='',exclude='',alerts=True)
lock=threading.Lock()
scan_started=None
worker=None
heartbeat=None
@contextmanager
def db():
    con=sqlite3.connect(folder/'radar.sqlite',timeout=15)
    try:
        with con:yield con
    finally:con.close()
def kv(k,fallback=None):
    with db() as c:
        r=c.execute('select v from settings where k=?',(k,)).fetchone()
        return json.loads(r[0]) if r else fallback
def save(k,v):
    with db() as c:c.execute('insert or replace into settings values (?,?)',(k,json.dumps(v)))
def init():
    with db() as c:
        c.executescript("""create table if not exists settings(k text primary key,v text);
        create table if not exists feed(url text primary key,body text,status text default 'Inbox', added integer,seen integer);""")
    if not kv('initialized'):
        ingest(json.loads(Path('snapshot.json').read_text(encoding='utf-8')),1797955200000)
        save('initialized',True)
def ingest(items,stamp=None):
    t=stamp or int(time.time()*1000)
    with db() as c:
        for item in items:
            if not domains(item['url']):continue
            c.execute('''insert into feed(url,body,added,seen) values(?,?,?,?)
            on conflict(url) do update set body=excluded.body,seen=excluded.seen''',(item['url'],json.dumps(item),t,t))
def feed():
    with db() as c:
        return [dict(json.loads(b),status=s,added=a,seen=t) for b,s,a,t in c.execute('select body,status,added,seen from feed order by added desc')]
def match(x,p):
    if x['status'] not in ('Saved','Inbox') or time.time()*1000-x['seen']>=8*86400000:return False
    if x.get('deadline') and x['deadline']<str(now().date()):return False
    if x.get('expires'):
        from datetime import datetime
        if datetime.fromisoformat(x['expires'])<=now():return False
    if x['kind']=='Hackathon':
        if not p['events'] or not (x.get('cashINR',0)>p['minimum'] or p['hiring'] and x.get('hiring')):return False
    elif not p['interns' if x['kind']=='Internship' else 'jobs']:return False
    s=' '.join(x[k] for k in ('title','org','location','benefit','details')).lower()
    words=lambda k:[w.strip().lower() for w in p[k].split(',') if w.strip()]
    return not any(w in s for w in words('exclude')) and (not words('include') or any(w in s for w in words('include')))
def mail_ready():return all(env.get(k) for k in ['SMTP_HOST','SMTP_USER','SMTP_PASSWORD','MAIL_TO'])
def digest():
    n=now()
    p=kv('rules',defaults)
    week=n.strftime('%G-%V')
    if not p['alerts'] or not mail_ready() or n.weekday()!=0 or n.hour<8 or kv('sent')==week:return
    prior=set(kv('reported',[]))
    if lock.locked():return
    # The digest must not send old data from the bundled example or a failed refresh.
    last=kv('last_ok',0)
    if last==0 or time.time()*1000-last>86400000:return
    rows=[x for x in feed() if x['seen']==last and match(x,p) and x['url'] not in prior]
    if not rows:return
    rows.sort(key=lambda r:r.get('deadline') or '9999')
    msg=EmailMessage()
    msg['Subject']='Shortlist | '+str(len(rows))+' new matches'
    msg['From']=env['SMTP_USER']
    msg['To']=env['MAIL_TO']
    note=health()['warning']
    msg.set_content((note+'\n\n' if note else '')+'\n\n'.join(f"{r['org']} — {r['title']}\n{r['benefit']} · {r['location']}\n{r['details']}\nDeadline: {r.get('deadline') or 'Not listed'}\n{r['url']}" for r in rows))
    with smtplib.SMTP(env['SMTP_HOST'],int(env.get('SMTP_PORT','587')),timeout=30) as smtp:
        smtp.starttls(context=ssl.create_default_context())
        smtp.login(env['SMTP_USER'],env['SMTP_PASSWORD'])
        smtp.send_message(msg)
        save('sent',week)
        save('reported',list(prior.union(x['url'] for x in rows)))
def scan():
    global scan_started
    if not lock.acquire(False):return
    try:
        scan_started=time.time()
        items,report=collect(kv('coverage',{}).get('pause_until',0))
        save('coverage',report)
        if not report['sources'] and not items:raise RuntimeError('no sources')
        stamp=int(time.time()*1000)
        ingest(items,stamp)
        save('candidate_count',len(items))
        save('last_good',stamp)
        save('last_ok',stamp)
        save('retry_after',0)
        save('scan',now().strftime('%d %b %Y %H:%M IST')+f" · {len(items)} candidates · {len(report['sources'])} source checks completed")
    except Exception as exc:
        save('retry_after',time.time()+900)
        save('last_ok',0)
        save('scan','Scan failed: '+type(exc).__name__)
    finally:
        scan_started=None
        lock.release()
def schedule():
    global heartbeat
    while True:
        heartbeat=time.time()
        try:
            retry=kv('retry_after',0)
            if (retry and time.time()>=retry) or (not retry and time.time()-kv('last_ok',0)/1000>=21600):
                scan()
            heartbeat=time.time()
            digest()
            save('mailerror','')
        except Exception as exc:
            save('mailerror','Scheduler or email error: '+type(exc).__name__)
        time.sleep(60)

def health():
    t=time.time()
    coverage=kv('coverage',{})
    last=kv('last_ok',0)
    good=kv('last_good',last)
    issues=[]
    partial=[]
    running=lock.locked()
    if worker is not None and (not worker.is_alive() or (heartbeat and t-heartbeat>300 and not running)):
        issues.append('The automatic scanner stopped responding. Restart Shortlist.')
    if running and scan_started and t-scan_started>900:
        issues.append('Scan has taken over 15 minutes. Check your connection and restart if stuck.')
    if kv('retry_after',0) or (not last and kv('scan','').startswith('Scan failed')):
        issues.append('The latest scan failed. Automatic retry in about 15 minutes.')
    if good and (t-good/1000>28800 or good/1000>t+300):
        issues.append('Last scan is stale or the laptop clock changed. Run a new scan.')
    if last and kv('candidate_count',None)==0:
        issues.append('No candidates returned across all sources. Check coverage before relying on this result.')
    if kv('mailerror',''):issues.append(kv('mailerror'))
    if coverage.get('issues'):partial.append(f"{len(coverage['issues'])} source checks failed.")
    if coverage.get('review'):partial.append(f"{len(coverage['review'])} event links could not be verified.")
    if issues:level='unreliable'
    elif not last:level='pending'
    elif partial:level='partial'
    else:level='current'
    labels={'unreliable':'Unreliable · Check required','pending':'Waiting for a live scan','partial':'Partial coverage','current':'Checks up to date'}
    text=' '.join(issues+partial)
    if level=='pending':text='The initial listings may be outdated. Wait for the first successful scan.'
    if level=='partial':text+=' Some opportunities may be missing.'
    if level=='unreliable':text+=' Do not rely on the current list alone.'
    if level=='current':text='No reported errors in the configured checks. Other openings may exist.'
    return dict(level=level,label=labels[level],warning=text if level!='current' else '',detail=text,
                lastGood=good,coverage=coverage,running=running,
                message=('Scanning… ' if running else '')+kv('scan','No scan completed yet.')+'\n'+('SMTP configured. ' if mail_ready() else 'Email not configured. '))
def update(path,obj):
    if path=='/api/rules':
        if set(obj)!=set(defaults) or any(type(obj[k])!=type(v) for k,v in defaults.items()):raise ValueError()
        if not 0<=obj['minimum']<=10**9 or max(len(obj[k]) for k in ['include','exclude'])>500:raise ValueError()
        save('rules',obj)
        return obj
    if path=='/api/scan':
        threading.Thread(target=scan,daemon=True).start()
        return health()
    if path!='/api/feed' or obj['status'] not in ['Inbox','Saved','Applied','Hidden']:raise ValueError()
    with db() as c:c.execute('update feed set status=? where url=?',(obj['status'],obj['url']))
    return feed()
class Handler(BaseHTTPRequestHandler):
    def reply(self,data,kind='application/json',status=200):
        if not isinstance(data,bytes):data=json.dumps(data).encode()
        self.send_response(status)
        if status==401:self.send_header('WWW-Authenticate','Basic realm="Shortlist"')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(data)
    def allowed(self):
        return hmac.compare_digest(self.headers.get('Authorization','').encode(),self.server.auth)
    def do_GET(self):
        if not self.allowed():return self.reply({},status=401)
        paths={'/api/feed':feed,'/api/rules':lambda:kv('rules',defaults),'/api/health':health}
        if self.path in paths:return self.reply(paths[self.path]())
        files={'/':('index.html','text/html'),'/app.js':('app.js','application/javascript'),'/globals.css':('globals.css','text/css'),'/favicon.svg':('favicon.svg','image/svg+xml')}
        if self.path not in files:return self.reply({},status=404)
        name,kind=files[self.path]
        self.reply((ROOT/'static'/name).read_bytes(),kind)
    def do_POST(self):
        if not self.allowed():return self.reply({},status=401)
        if self.headers.get_content_type()!='application/json' or self.headers.get('Sec-Fetch-Site')=='cross-site':return self.reply({},status=403)
        try:
            size=int(self.headers['Content-Length'])
            if not 0<size<10000:raise ValueError()
            self.reply(update(self.path,json.loads(self.rfile.read(size))))
        except (TypeError,KeyError,ValueError):self.reply({},status=400)
def server(port):
    pw=env.get('APP_PASSWORD')
    if not pw:
        pw=kv('localpass') or secrets.token_urlsafe(18)
        save('localpass',pw)
        if env.get('BIND','127.0.0.1')!='127.0.0.1':raise SystemExit('Set APP_PASSWORD before network deployment')
        print('Local login: owner / '+pw,flush=True)
    if len(pw)<12:raise SystemExit('Use at least 12 characters for APP_PASSWORD')
    httpd=ThreadingHTTPServer((env.get('BIND','127.0.0.1'),port),Handler)
    httpd.auth=b'Basic '+base64.b64encode(('owner:'+pw).encode())
    return httpd
def pulse(srv,path):
    import http.client
    while True:
        conn=http.client.HTTPConnection('127.0.0.1',srv.server_port,timeout=6)
        try:
            conn.request('GET','/api/health',headers={'Authorization':srv.auth.decode()})
            reply=conn.getresponse()
            if reply.status==200:
                data=json.loads(reply.read())
                msg=dict(stamp=time.monotonic_ns(),port=srv.server_port,level=data['level'],warning=data['warning'])
                tmp=path.with_suffix('.tmp')
                tmp.write_text(json.dumps(msg),encoding='utf8')
                tmp.replace(path)
        except (OSError,ValueError,http.client.HTTPException):pass
        finally:conn.close()
        time.sleep(25)

if __name__=='__main__':
    init()
    srv=server(int(env.get('PORT','8787')))
    worker=threading.Thread(target=schedule,daemon=True)
    worker.start()
    print('Open http://127.0.0.1:'+str(srv.server_port),flush=True)
    if env.get('SHORTLIST_WATCH') and srv.server_address[0]=='127.0.0.1':
        threading.Thread(target=pulse,args=(srv,Path(env['SHORTLIST_WATCH'])),daemon=True).start()
    srv.serve_forever()
