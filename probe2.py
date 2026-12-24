"""Fixture checks: encoding, base URL, odd markup."""
import subprocess, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGES = {
    '/latin1': ('text/html; charset=iso-8859-1', '<html><head><meta charset="iso-8859-1"><title>Caf\xe9</title></head><body><p>Cr\xe8me br\xfbl\xe9e</p></body></html>'.encode('latin-1')),
    '/latin1_http': ('text/html; charset=iso-8859-1', '<html><head><title>Caf\xe9</title></head><body><p>Cr\xe8me br\xfbl\xe9e</p></body></html>'.encode('latin-1')),
    '/sjis': ('text/html; charset=shift_jis', '<html><head><meta charset="shift_jis"><title>\u9752\u7a7a\u6587\u5eab</title></head><body><p>\u65e5\u672c\u8a9e</p></body></html>'.encode('shift_jis')),
    '/utf8_nometa': ('text/html', '<title>caf\u00e9</title><p>\u65e5\u672c\u8a9e</p>'.encode('utf-8')),
    '/base': ('text/html; charset=utf-8', b'<base href="https://other.example/x/"><a href="y">rel</a>'),
    '/meta_refresh': ('text/html; charset=utf-8', b'<meta http-equiv="refresh" content="0;url=/final"><p>gone</p>'),
    '/final': ('text/html; charset=utf-8', b'<title>Final</title><p>landed</p>'),
    '/big': ('text/html; charset=utf-8', ('<p>' + 'x' * 1000 + '</p>').encode() * 5000),
}

class Site(BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_GET(self):
        ctype, body = PAGES.get(self.path, ('text/html', b'<p>missing</p>'))
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.end_headers()
        self.wfile.write(body)

site = ThreadingHTTPServer(('127.0.0.1', 0), Site)
threading.Thread(target=site.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{site.server_port}'

def run(page, *args):
    t = subprocess.run(['./feather', base + page, *args], capture_output=True, text=True, timeout=60)
    return t.returncode, t.stdout

checks = [
    ('latin1 title (meta)', '/latin1', ['title'], 'Caf\u00e9'),
    ('latin1 http header only', '/latin1_http', ['title'], 'Caf\u00e9'),
    ('latin1 text', '/latin1', ['text'], 'Cr\u00e8me br\u00fbl\u00e9e'),
    ('sjis title', '/sjis', ['title'], '\u9752\u7a7a\u6587\u5eab'),
    ('sjis text', '/sjis', ['text'], '\u65e5\u672c\u8a9e'),
    ('utf8 no meta title', '/utf8_nometa', ['title'], 'caf\u00e9'),
    ('utf8 no meta text', '/utf8_nometa', ['text'], '\u65e5\u672c\u8a9e'),
    ('base href ignored', '/base', ['links'], 'http://127.0.0.1:' + str(site.server_port) + '/y'),
    ('meta refresh empty title', '/meta_refresh', ['title'], ''),
]
for name, page, args, want in checks:
    rc, got = run(page, *args)
    ok = rc == 0 and got.strip() == want
    print(('PASS ' if ok else 'FAIL ') + name, rc, repr(got.strip()[:50]), 'want', repr(want[:50]))
rc, got = run('/big', 'text')
print(('PASS ' if rc == 0 and got.count('x') == 5_000_000 else 'FAIL ') + 'big text', len(got))
