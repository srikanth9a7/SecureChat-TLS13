"""Security-focused tests using actual local TLS connections (no network internet)."""
import ssl
import tempfile
import threading
import time
import unittest
import uuid
from pathlib import Path

from scripts.generate_certificates import create_certificates
from src.client import get_messages, send_message
from src.server import make_server


class SecureChatSecurityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix='securechat-tests-')
        cls.cert_dir = create_certificates(Path(cls.tmp.name))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def start_server(self, certificate='server', tls12_only=False):
        server = make_server(0, self.cert_dir, certificate=certificate,
                             tls12_only=tls12_only)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(lambda: (server.shutdown(), server.server_close(), thread.join(timeout=3)))
        return server.server_port

    def test_01_authenticated_tls_13_message(self):
        port = self.start_server()
        code, data, version = send_message('Maya', 'Safe hello', port=port,
                                           ca_file=self.cert_dir / 'trusted_ca.pem')
        self.assertEqual((code, version), (201, 'TLSv1.3'))
        self.assertTrue(data['accepted'])

    def test_02_second_participant_receives_message(self):
        port = self.start_server()
        send_message('Noah', 'Received through TLS', port=port,
                     ca_file=self.cert_dir / 'trusted_ca.pem')
        code, data, version = get_messages(port=port, ca_file=self.cert_dir / 'trusted_ca.pem')
        self.assertEqual((code, version), (200, 'TLSv1.3'))
        self.assertEqual(data['messages'][0]['sender'], 'Noah')

    def test_03_impostor_certificate_is_rejected(self):
        port = self.start_server(certificate='impostor')
        with self.assertRaises(ssl.SSLCertVerificationError):
            get_messages(port=port, ca_file=self.cert_dir / 'trusted_ca.pem')

    def test_04_wrong_hostname_is_rejected(self):
        port = self.start_server(certificate='wronghost')
        with self.assertRaises(ssl.SSLCertVerificationError):
            get_messages(port=port, ca_file=self.cert_dir / 'trusted_ca.pem')

    def test_05_tls12_downgrade_is_rejected(self):
        port = self.start_server(tls12_only=True)
        with self.assertRaises(ssl.SSLError):
            get_messages(port=port, ca_file=self.cert_dir / 'trusted_ca.pem')

    def test_06_replayed_nonce_is_rejected(self):
        port = self.start_server()
        nonce = str(uuid.uuid4())
        timestamp = int(time.time())
        first = send_message('Maya', 'First', port=port, nonce=nonce, sent_at=timestamp,
                             ca_file=self.cert_dir / 'trusted_ca.pem')
        repeated = send_message('Maya', 'Replay', port=port, nonce=nonce, sent_at=timestamp,
                                ca_file=self.cert_dir / 'trusted_ca.pem')
        self.assertEqual((first[0], repeated[0]), (201, 409))
        self.assertIn('replay', repeated[1]['error'])

    def test_07_outdated_message_is_rejected(self):
        port = self.start_server()
        status, data, _ = send_message('Maya', 'Too late', port=port,
                                       sent_at=int(time.time()) - 600,
                                       ca_file=self.cert_dir / 'trusted_ca.pem')
        self.assertEqual(status, 400)
        self.assertIn('timestamp', data['error'])

    def test_08_invalid_or_oversized_message_is_rejected(self):
        port = self.start_server()
        status, data, _ = send_message('Noah', 'a' * 281, port=port,
                                       ca_file=self.cert_dir / 'trusted_ca.pem')
        self.assertEqual(status, 400)
        self.assertIn('1–280', data['error'])


if __name__ == '__main__':
    unittest.main()
