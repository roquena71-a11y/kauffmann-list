# Servidor estático local que imita GitHub Pages: gzip en json/js/html/css, ETag, max-age=600. Uso: serve.py DIR PUERTO
import sys, os, gzip, mimetypes, hashlib, http.server, socketserver
ROOT, PORT = os.path.abspath(sys.argv[1]), int(sys.argv[2])
GZ = {}
mimetypes.add_type('application/manifest+json', '.webmanifest')
class H(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(self, *a): pass
    def do_HEAD(self): self.do_GET()
    def do_GET(self):
        p = self.path.split('?')[0].split('#')[0]
        if p.startswith('/kauffmann-list/'): p = p[len('/kauffmann-list'):]
        fp = os.path.normpath(os.path.join(ROOT, p.lstrip('/')))
        if os.path.isdir(fp): fp = os.path.join(fp, 'index.html')
        if not fp.startswith(ROOT) or not os.path.isfile(fp):
            b = b'404'; self.send_response(404); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b); return
        ct = mimetypes.guess_type(fp)[0] or 'application/octet-stream'
        st = os.stat(fp); etag = '"%x-%x"' % (st.st_mtime_ns, st.st_size)
        if self.headers.get('If-None-Match') == etag:
            self.send_response(304); self.send_header('ETag', etag); self.end_headers(); return
        if ct.split(';')[0] in ('application/json','application/javascript','text/javascript','text/html','text/css','text/plain','application/xml','image/svg+xml') or fp.endswith(('.json','.jsonld','.js','.css','.html')):
            k = (fp, st.st_mtime_ns)
            if k not in GZ: GZ[k] = gzip.compress(open(fp,'rb').read(), 6)
            body = GZ[k]; enc = 'gzip'
        else:
            body = open(fp,'rb').read(); enc = None
        self.send_response(200); self.send_header('Content-Type', ct + ('; charset=utf-8' if ct.startswith('text') or 'json' in ct or 'javascript' in ct else ''))
        self.send_header('Content-Length', str(len(body))); self.send_header('ETag', etag); self.send_header('Cache-Control', 'max-age=600')
        if enc: self.send_header('Content-Encoding', enc)
        self.end_headers()
        try: self.wfile.write(body)
        except Exception: pass
class S(socketserver.ThreadingMixIn, http.server.HTTPServer): daemon_threads = True; allow_reuse_address = True
S(('127.0.0.1', PORT), H).serve_forever()
