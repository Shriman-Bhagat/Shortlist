import app,json,sys
from pathlib import Path
app.init()
p=Path('ledger.json')
if sys.argv[1]=='scan':
    app.scan()
    print(app.kv('scan'))
    if app.kv('scan').startswith('Scan failed'):raise SystemExit(1)
elif sys.argv[1]=='mail':
    if not app.mail_ready():raise SystemExit('Missing SMTP configuration')
    if p.exists():
        for k,v in json.loads(p.read_text()).items():
            if k in ('sent','reported'):app.save(k,v)
    app.update('/api/rules',json.loads(Path('weekly-rules.json').read_text()))
    app.digest()
    p.write_text(json.dumps({'sent':app.kv('sent'),'reported':app.kv('reported',[])}))
