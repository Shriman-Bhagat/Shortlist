import tempfile, unittest, threading, json, urllib.request as http, urllib.error, os
from unittest.mock import patch,MagicMock
import app,scanner
from pathlib import Path
from datetime import datetime
class Tests(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory()
    app.folder=Path(self.tmp.name)
    app.init()
    self.ey=json.loads(Path('snapshot.json').read_text(encoding='utf8'))[0]
 def tearDown(self):self.tmp.cleanup()
 def test_ey(self):
    row={'title':'EY Techathon 7.0','regn_open':'1','regnRequirements':{'end_regn_dt':'2027-01-15T23:59:06+05:30'},'public_url':'competitions/ey-1839992','details':'National finalists may be considered for PPIs','prizes':[{'cash':300000,'rank':'Winner','currencyCode':'INR'}]}
    with patch('scanner.now',return_value=datetime(2026,12,22,tzinfo=scanner.IST)):
        x=scanner.unstop(row)
        self.assertEqual((x['deadline'],x['cashINR'],x['hiring']),('2027-01-15',300000,True))
 def test_cash(self):
    self.assertEqual(scanner.money('Prize pool ₹1,00,000')[0],0)
    self.assertEqual(scanner.money('Winner: Cash prize of INR 3,00,000')[0],300000)
    self.assertEqual(scanner.money('First prize $1000 credits')[0],0)
    r=dict(self.ey,deadline=None,cashINR=60000,hiring=False,status='Inbox',seen=int(app.time.time()*1000))
    self.assertFalse(app.match(r,app.defaults))
    self.assertTrue(app.match(dict(r,hiring=True),app.defaults))
    self.assertFalse(app.match(dict(r,hiring=True),dict(app.defaults,exclude='EY')))
 def test_digest(self):
    with patch('app.now',return_value=datetime(2026,12,28,9,tzinfo=scanner.IST)),patch('app.mail_ready',return_value=True),patch.dict(os.environ,SMTP_HOST='example.com',SMTP_USER='a@example.com',SMTP_PASSWORD='example',MAIL_TO='b@example.com'),patch('app.smtplib.SMTP') as smtp:
        app.ingest([dict(self.ey,deadline=None)])
        app.digest()
        smtp.assert_not_called()
        app.save('last_ok',max(r['seen'] for r in app.feed()))
        app.digest();app.digest()
        self.assertEqual(smtp.return_value.__enter__.return_value.send_message.call_count,1)
 def test_api(self):
    with patch.dict(os.environ,APP_PASSWORD='example-test-123',BIND='127.0.0.1'):
        server=app.server(0)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    def call(path,data=None,auth=True):
        headers={'Content-Type':'application/json'}
        if auth:headers['Authorization']=server.auth.decode()
        with http.urlopen(http.Request('http://127.0.0.1:'+str(server.server_port)+path,data=json.dumps(data).encode() if data else None,headers=headers)) as res:return res.read()
    try:
        with self.assertRaises(urllib.error.HTTPError) as err:call('/api/feed',auth=False)
        self.assertEqual(err.exception.code,401)
        self.assertIn(b'Shortlist',call('/'))
        call('/api/rules',dict(app.defaults,minimum=90000))
        self.assertEqual(json.loads(call('/api/rules'))['minimum'],90000)
        call('/api/feed',dict(url=self.ey['url'],status='Saved'))
        app.ingest([self.ey])
        self.assertEqual([x['status'] for x in json.loads(call('/api/feed')) if x['url']==self.ey['url']],['Saved'])
    finally:server.shutdown();server.server_close()
if __name__=='__main__':unittest.main()
