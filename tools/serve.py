"""The website on this computer, with the same short addresses as on Cloudflare: python3 tools/serve.py  ->  http://127.0.0.1:8791/"""
import http.server, os, sys
PUB = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'public'))


class Pages(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=PUB, **k)

    def log_message(self, *a): pass

    def send_head(self):
        p = self.path.split('?')[0].split('#')[0]
        if p != '/' and not os.path.splitext(p)[1] and os.path.exists(PUB + p.rstrip('/') + '.html'): self.path = p.rstrip('/') + '.html'
        elif not os.path.exists(PUB + p): self.send_response(404); b = open(PUB + '/404.html', 'rb').read(); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b); return None
        return super().send_head()


http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1]) if len(sys.argv) > 1 else 8791), Pages).serve_forever()
