"""Visor local. El modo --python procesa cada fotograma en este equipo."""
import argparse
import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent / 'web'
TYPES = {'.html':'text/html; charset=utf-8', '.js':'text/javascript', '.mjs':'text/javascript',
         '.css':'text/css', '.task':'application/octet-stream', '.wasm':'application/wasm',
         '.txt':'text/plain', '.svg':'image/svg+xml'}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, data, mime):
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Frame-Options', 'DENY')
        self.send_header('Permissions-Policy', 'microphone=(), camera=(self), display-capture=(self)')
        self.send_header('Cross-Origin-Resource-Policy', 'same-origin')
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.headers.get('Host') != self.server.addr:
            return self.send_error(403)
        path = urlsplit(self.path).path.strip('/') or 'index.html'
        item = (ROOT / path).resolve()
        if ROOT not in item.parents or item.suffix not in TYPES or not item.is_file():
            return self.send_error(404)
        self.reply(item.read_bytes(), TYPES[item.suffix])

    def do_POST(self):
        if (not self.server.engine or self.path != '/frame' or
                self.headers.get('Host') != self.server.addr or
                self.headers.get('Origin') != 'http://' + self.server.addr or
                self.headers.get('Content-Type') != 'image/jpeg'):
            return self.send_error(403)
        try:
            size = int(self.headers.get('Content-Length', 0))
            if not 0 < size < 1500000:
                return self.send_error(413)
            data = self.rfile.read(size)
            with self.server.lock:
                result = self.server.engine.analyze(data)
        except (ValueError, RuntimeError):
            return self.send_error(400)
        self.reply(json.dumps(result).encode(), 'application/json')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='NexaVision · visor de movimiento')
    parser.add_argument('--python', action='store_true', help='Usar MediaPipe de Python')
    parser.add_argument('--port', type=int, default=0)
    parser.add_argument('--no-browser', action='store_true')
    args = parser.parse_args()
    with ThreadingHTTPServer(('127.0.0.1', args.port), Handler) as server:
        server.addr = '127.0.0.1:' + str(server.server_port)
        server.lock = threading.Lock()
        server.engine = None
        if args.python:
            from motor import Engine
            server.engine = Engine(ROOT / 'models')
        url = 'http://' + server.addr + ('/?motor=python' if args.python else '/')
        print('NexaVision ·', url, '· Ctrl+C para salir', flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            if server.engine:
                server.engine.close()
