import tempfile,time,unittest,json
from pathlib import Path
from unittest.mock import patch,Mock
import app,monitor

class Reliability(unittest.TestCase):
 def setUp(self):
    home=tempfile.TemporaryDirectory()
    self.addCleanup(home.cleanup)
    original=app.folder
    self.addCleanup(setattr,app,'folder',original)
    app.folder=Path(home.name)
    app.init()
 def test_snapshot_never_implies_success(self):
    self.assertEqual(app.health()['level'],'pending')
 def test_partial_then_recovery(self):
    app.save('last_ok',int(time.time()*1000))
    for k in ['review','issues']:
        app.save('coverage',{k:['failed']})
        self.assertEqual(app.health()['level'],'partial')
    app.save('coverage',{})
    self.assertEqual(app.health()['level'],'current')
 def test_stale(self):
    app.save('last_ok',int((time.time()-28801)*1000))
    self.assertEqual(app.health()['level'],'unreliable')
 def test_error_and_retry(self):
    with patch('app.collect',side_effect=TimeoutError()):app.scan()
    self.assertEqual(app.health()['level'],'unreliable')
    self.assertGreater(app.kv('retry_after'),time.time())
    self.assertEqual(app.kv('last_ok'),0)
 def test_empty_scan(self):
    with patch('app.collect',return_value=([],{'sources':['demo']})):app.scan()
    self.assertEqual(app.health()['level'],'unreliable')
 def test_alert_once_then_process_exit(self):
    f=app.folder/'pulse'
    f.write_text(json.dumps(dict(stamp=1,level='unreliable',port=8787,warning='Scan failed')))
    child=Mock()
    child.poll.side_effect=[None,None,1]
    with patch('monitor.warn') as notify,patch('monitor.time.sleep'):
        monitor.supervise(child,f,False)
        self.assertEqual(notify.call_count,2)
 def test_email_failure(self):
    app.save('mailerror','SMTP error')
    self.assertEqual(app.health()['level'],'unreliable')
