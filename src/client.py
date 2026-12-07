"""SecureChat authenticated-TLS transport. Certificate checks are never bypassed."""
from __future__ import annotations

import http.client
import json
import ssl
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def trusted_context(ca_file=None):
    ca_file = Path(ca_file) if ca_file else ROOT / '.certs' / 'trusted_ca.pem'
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.minimum_version = ssl.TLSVersion.TLSv1_3
    context.verify_mode = ssl.CERT_REQUIRED
    context.check_hostname = True
    context.load_verify_locations(cafile=str(ca_file))
    return context


def request(method, path, payload=None, *, host='localhost', port=8765, ca_file=None):
    context = trusted_context(ca_file)
    connection = http.client.HTTPSConnection(host, port, context=context, timeout=4)
    headers = {'Accept': 'application/json'}
    body = None
    if payload is not None:
        body = json.dumps(payload).encode('utf-8')
        headers['Content-Type'] = 'application/json'
    try:
        connection.request(method, path, body=body, headers=headers)
        version = connection.sock.version()  # TLS version of ACTUAL negotiated connection.
        response = connection.getresponse()
        data = json.loads(response.read().decode('utf-8'))
        return response.status, data, version
    finally:
        connection.close()


def send_message(sender, body, *, port=8765, ca_file=None, nonce=None, sent_at=None):
    packet = {'sender': sender, 'body': body,
              'nonce': nonce or str(uuid.uuid4()),
              'sent_at': sent_at if sent_at is not None else int(time.time())}
    return request('POST', '/api/send', packet, port=port, ca_file=ca_file)


def get_messages(*, port=8765, ca_file=None):
    return request('GET', '/api/messages', port=port, ca_file=ca_file)
