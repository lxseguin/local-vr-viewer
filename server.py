#!/usr/bin/env python3
"""
Local VR Model Viewer - Python server (HTTPS)
Usage: python3 server.py <path-to-3d-file> [port]
"""

import sys
import ssl
import json
import socket
import subprocess
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse
from pathlib import Path

SUPPORTED = {'.glb', '.gltf', '.obj', '.stl'}
PUBLIC_DIR = Path(__file__).parent / 'public'
CERT_FILE  = Path(__file__).parent / 'cert.pem'
KEY_FILE   = Path(__file__).parent / 'key.pem'


def ensure_cert():
    if CERT_FILE.exists() and KEY_FILE.exists():
        return
    print('  Generating self-signed SSL certificate...')
    subprocess.run([
        'openssl', 'req', '-x509', '-newkey', 'rsa:2048',
        '-keyout', str(KEY_FILE),
        '-out',    str(CERT_FILE),
        '-days', '825', '-nodes',
        '-subj', '/CN=localvr/O=VRViewer'
    ], check=True, capture_output=True)
    print('  Certificate ready.\n')


def get_local_ips():
    ips = []
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ips.append(s.getsockname()[0])
        s.close()
    except Exception:
        pass
    hostname = socket.gethostname()
    try:
        for addr in socket.getaddrinfo(hostname, None):
            ip = addr[4][0]
            if ip.startswith(('192.', '10.', '172.')) and ':' not in ip:
                if ip not in ips:
                    ips.append(ip)
    except Exception:
        pass
    return ips


class VRHandler(SimpleHTTPRequestHandler):
    model_path: Path = None
    model_dir:  Path = None

    def translate_path(self, path):
        parsed   = urlparse(path)
        url_path = parsed.path.lstrip('/')

        if url_path in ('', 'index.html'):
            return str(PUBLIC_DIR / 'index.html')

        if url_path.startswith('model-dir/'):
            return str(self.model_dir / url_path[len('model-dir/'):])

        pub = PUBLIC_DIR / url_path
        return str(pub)          # 404 if not found — that's correct

    def do_GET(self):
        parsed = urlparse(self.path)
        path   = parsed.path

        ext = self.model_path.suffix.lower()

        if path == '/model' + ext:
            self.serve_file(self.model_path)
            return

        if path == '/api/model-info':
            body = json.dumps({
                'filename': self.model_path.name,
                'ext':      ext,
                'url':      '/model' + ext,
                'dirUrl':   '/model-dir/' + self.model_path.name,
            }).encode()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', len(body))
            self.end_headers()
            self.wfile.write(body)
            return

        if path == '/favicon.ico':
            self.send_response(204)
            self.end_headers()
            return

        super().do_GET()

    def serve_file(self, file_path: Path):
        try:
            data = file_path.read_bytes()
        except OSError:
            self.send_error(404)
            return
        mime = {
            '.glb':  'model/gltf-binary',
            '.gltf': 'model/gltf+json',
            '.obj':  'text/plain',
            '.mtl':  'text/plain',
            '.stl':  'model/stl',
            '.png':  'image/png',
            '.jpg':  'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.webp': 'image/webp',
        }.get(file_path.suffix.lower(), 'application/octet-stream')
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', len(data))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        super().log_message(fmt, *args)


def main():
    if len(sys.argv) < 2:
        print('\nUsage: python3 server.py <path-to-3d-file> [port]\n')
        print('Supported: .glb  .gltf  .obj  .stl\n')
        sys.exit(1)

    model_path = Path(sys.argv[1]).resolve()
    port       = int(sys.argv[2]) if len(sys.argv) > 2 else 8080

    if not model_path.exists():
        print(f'\nFile not found: {model_path}\n')
        sys.exit(1)

    if model_path.suffix.lower() not in SUPPORTED:
        print(f'\nUnsupported format: {model_path.suffix}')
        print(f'Supported: {" ".join(SUPPORTED)}\n')
        sys.exit(1)

    ensure_cert()

    VRHandler.model_path = model_path
    VRHandler.model_dir  = model_path.parent

    server = None
    for p in range(port, port + 5):
        try:
            server = HTTPServer(('0.0.0.0', p), VRHandler)
            port = p
            break
        except OSError:
            print(f'  Port {p} busy, trying {p + 1}...')
    if server is None:
        print(f'\nNo free ports in range {port}–{port+4}\n')
        sys.exit(1)

    # Wrap with TLS — WebXR requires HTTPS
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(str(CERT_FILE), str(KEY_FILE))
    server.socket = ctx.wrap_socket(server.socket, server_side=True)

    ips = get_local_ips()
    print('\n╔══════════════════════════════════════╗')
    print('║        VR Model Viewer (HTTPS)       ║')
    print('╚══════════════════════════════════════╝')
    print(f'\n  Model : {model_path.name}')
    print(f'  Local : https://localhost:{port}\n')
    if ips:
        print('  Open on Quest Browser:')
        for ip in ips:
            print(f'    https://{ip}:{port}')
        print()
        print('  ⚠  First visit: Quest will warn "connection not private".')
        print('     Tap Advanced → Proceed to open the page.')
    else:
        print('  (No LAN IP detected — check Wi-Fi)')
    print('\n  Ctrl+C to stop.\n')

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nStopped.\n')


if __name__ == '__main__':
    main()
