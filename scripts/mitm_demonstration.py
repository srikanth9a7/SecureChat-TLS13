"""Print human-readable evidence that actual hostile TLS handshakes get blocked."""
from __future__ import annotations

import ssl
import tempfile
import threading
from pathlib import Path

from scripts.generate_certificates import create_certificates
from src.client import get_messages
from src.server import make_server


def check(label, certdir, **server_options):
    server = make_server(0, certdir, **server_options)
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        try:
            result = get_messages(port=server.server_port,
                                  ca_file=certdir / 'trusted_ca.pem')
            if server_options:
                print(f'FAIL  {label}: unexpected successful connection: {result[2]}')
                return False
            print(f'PASS  {label}: authenticated {result[2]} connection')
            return True
        except ssl.SSLCertVerificationError:
            print(f'PASS  {label}: certificate verification blocked the connection')
            return bool(server_options)
        except ssl.SSLError:
            print(f'PASS  {label}: TLS protocol negotiation blocked the connection')
            return bool(server_options)
    finally:
        server.shutdown()
        server.server_close()
        worker.join(timeout=3)


def main():
    with tempfile.TemporaryDirectory(prefix='securechat-demo-') as folder:
        certdir = create_certificates(Path(folder))
        results = [
            check('Trusted localhost certificate', certdir),
            check('Impostor CA (simulated MITM)', certdir, certificate='impostor'),
            check('Wrong server hostname', certdir, certificate='wronghost'),
            check('TLS 1.2-only downgrade', certdir, tls12_only=True),
        ]
        print(f'\nRESULT: {sum(results)}/{len(results)} checks behaved as designed.')
        raise SystemExit(0 if all(results) else 1)


if __name__ == '__main__':
    main()
