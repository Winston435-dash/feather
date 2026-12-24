import subprocess, threading, tempfile, time, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

class Site(BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_GET(self):
        if self.path == '/':
            self.send_response(302)
            self.send_header('Location', '/real/page')
            self.end_headers()
            return
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(b'''<!doctype html><title>Fixture</title><body><h1>A &amp; B</h1><a href="next">Next</a>
        <input><button>Go</button><output></output><script>document.querySelector('button').onclick=()=>document.querySelector('output').textContent=document.querySelector('input').value</script>''')

site = ThreadingHTTPServer(('127.0.0.1',0),Site)
threading.Thread(target=site.serve_forever,daemon=True).start()
base = 'http://127.0.0.1:%s/' % site.server_port

def run(*args):
    return subprocess.check_output(['./feather',base,*args],text=True,timeout=45).strip()

assert run('links') == base+'real/next'
assert run('xpath','//h1') == 'A & B'
assert 'onclick' not in run() and 'onclick' in run('html')
assert subprocess.call(['./feather','file:///etc/hosts'],stderr=subprocess.DEVNULL) != 0
print('static OK',flush=True)
if '--static' in sys.argv: sys.exit()
with tempfile.TemporaryDirectory() as tmp:
    shot=Path(tmp)/'shot.png'
    assert run('--js','fill','input','Hallo','click','button','wait','output','screenshot',str(shot),'read','output')=='Hallo'
    assert shot.read_bytes().startswith(b'\x89PNG')
assert run('--js','eval','document.title')=='Fixture'
print('interaction OK',flush=True)
