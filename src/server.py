"""Local TLS 1.3 messaging demo server; intentionally not a production messaging service."""
from __future__ import annotations

import argparse
import json
import ssl
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTICIPANTS = {'Srikanth', 'Kalyan'}  # Demo labels, NOT verified identities.
MAX_PAYLOAD = 4096


class ChatState:
    def __init__(self):
        self.lock = threading.Lock()
        self.messages = []
        self.seen = {}

    def add(self, payload):
        if not isinstance(payload, dict):
            return 400, 'Request must be a JSON object.'
        sender, body = payload.get('sender'), payload.get('body')
        nonce, sent_at = payload.get('nonce'), payload.get('sent_at')
        if sender not in PARTICIPANTS:
            return 400, 'Invalid demo participant.'
        if not isinstance(body, str) or not 1 <= len(body.strip()) <= 280:
            return 400, 'Message must contain 1–280 characters.'
        if not isinstance(nonce, str):
            return 400, 'Missing message nonce.'
        try:
            if str(uuid.UUID(nonce, version=4)) != nonce or uuid.UUID(nonce).version != 4:
                return 400, 'Nonce must be a UUIDv4.'
        except (ValueError, AttributeError):
            return 400, 'Invalid nonce.'
        if type(sent_at) not in (int, float) or abs(time.time() - sent_at) > 120:
            return 400, 'Message timestamp is outside the allowed window.'
        with self.lock:
            # Bound memory for the replay cache; expire after 3 minutes.
            cutoff = time.time() - 180
            self.seen = {k: t for k, t in self.seen.items() if t >= cutoff}
            if nonce in self.seen:
                return 409, 'Repeated nonce blocked (replay).'
            self.seen[nonce] = time.time()
            item = {'id': len(self.messages) + 1, 'sender': sender,
                    'body': body.strip(), 'sent_at': int(sent_at)}
            self.messages.append(item)
            self.messages = self.messages[-100:]
        return 201, item

    def list_messages(self):
        with self.lock:
            return list(self.messages)


class SecureChatHandler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, fmt, *args):
        pass  # Avoid logging messages or other personal text in console output.

    def respond(self, status, data):
        raw = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path != '/api/messages':
            self.respond(404, {'error': 'Unknown endpoint.'})
            return
        self.respond(200, {'messages': self.server.chat_state.list_messages()})

    def do_POST(self):
        if self.path != '/api/send':
            self.respond(404, {'error': 'Unknown endpoint.'})
            return
        try:
            size = int(self.headers.get('Content-Length', '-1'))
            if not 1 <= size <= MAX_PAYLOAD:
                self.respond(413, {'error': 'Request too large or empty.'})
                return
            raw = self.rfile.read(size)
            payload = json.loads(raw.decode('utf-8'))
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
            self.respond(400, {'error': 'Malformed message.'})
            return
        status, result = self.server.chat_state.add(payload)
        if isinstance(result, str):
            self.respond(status, {'error': result})
        else:
            self.respond(status, {'accepted': True, 'message': result})


class ChatHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def make_server(port=8765, cert_dir=None, certificate='server', tls12_only=False):
    cert_dir = Path(cert_dir) if cert_dir else ROOT / '.certs'
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    if tls12_only:
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        ctx.maximum_version = ssl.TLSVersion.TLSv1_2
    else:
        ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    ctx.load_cert_chain(str(cert_dir / f'{certificate}.pem'), str(cert_dir / f'{certificate}.key'))
    server = ChatHTTPServer(('127.0.0.1', port), SecureChatHandler)
    server.chat_state = ChatState()
    server.socket = ctx.wrap_socket(server.socket, server_side=True)
    return server


def main():
    parser = argparse.ArgumentParser(description='SecureChat localhost TLS server')
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--cert-dir', type=Path, default=ROOT / '.certs')
    args = parser.parse_args()
    if not (args.cert_dir / 'server.pem').exists():
        raise SystemExit('First run: python scripts/generate_certificates.py')
    server = make_server(args.port, args.cert_dir)
    print(f'[SecureChat] LISTENING on localhost:{server.server_port}', flush=True)
    print('[SecureChat] TLS 1.3 minimum; temporary certificates; server bound to 127.0.0.1', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\n[SecureChat] Stopped.', flush=True)
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
