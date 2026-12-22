"""Local Windows launcher and independent supervisor. No outbound notifications."""
import json, os, subprocess, sys, tempfile, threading, time, webbrowser
from pathlib import Path

def warn(text):
    print('WARNING:',text,flush=True)
    if os.name=='nt':
        def popup():
            import ctypes
            ctypes.windll.user32.MessageBoxW(None,text,'Shortlist · Check required',0x10030)
        threading.Thread(target=popup,daemon=False).start()

def supervise(child,path,open_browser=True):
    alerted=False
    opened=False
    start=time.monotonic()
    last=None
    while child.poll() is None:
        try:
            state=json.loads(path.read_text(encoding='utf8'))
            if not opened:
                opened=True
                if open_browser:webbrowser.open('http://127.0.0.1:'+str(state['port']))
            if state['stamp']!=last:
                last=state['stamp']
                start=time.monotonic()
                if state['level']=='unreliable':
                    if not alerted:warn(state['warning'])
                    alerted=True
                elif state['level'] in ('current','partial'):
                    if alerted:print('Service resumed. Check coverage on the dashboard.',flush=True)
                    alerted=False
        except (OSError, ValueError,KeyError):pass
        if time.monotonic()-start>100 and not alerted:
            warn('Shortlist stopped responding. Check the console and restart the app.')
            alerted=True
        time.sleep(3)
    warn('Shortlist stopped unexpectedly. Scans and email have stopped. Check the console and restart start.bat.')

def launch():
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/'status.json'
        child=subprocess.Popen([sys.executable,'-u',str(Path(__file__).resolve().with_name('app.py'))],
                               env=dict(os.environ,SHORTLIST_WATCH=str(path)))
        try:supervise(child,path)
        except KeyboardInterrupt:print('Shortlist stopped by user.')
        finally:
            if child.poll() is None:
                child.terminate()
                child.wait()
if __name__=='__main__':launch()
