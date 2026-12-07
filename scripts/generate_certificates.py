"""Create temporary LOCAL lab certificates; never upload generated private keys.

Run: python scripts/generate_certificates.py
Requires: pip install -r requirements.txt
"""
from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

PROJECT = Path(__file__).resolve().parents[1]


def _key():
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


def _name(common_name: str):
    return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, common_name)])


def _write_key(path: Path, key):
    path.write_bytes(key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ))


def create_certificates(directory: Path):
    directory.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)

    def authority(label: str, prefix: str):
        key = _key()
        name = _name(label)
        cert = (
            x509.CertificateBuilder()
            .subject_name(name).issuer_name(name).public_key(key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(now - timedelta(days=1))
            .not_valid_after(now + timedelta(days=7))
            .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
            .add_extension(x509.KeyUsage(
                digital_signature=True, content_commitment=False, key_encipherment=False,
                data_encipherment=False, key_agreement=False, key_cert_sign=True,
                crl_sign=True, encipher_only=False, decipher_only=False,
            ), critical=True)
            .sign(key, hashes.SHA256())
        )
        (directory / f'{prefix}_ca.pem').write_bytes(cert.public_bytes(serialization.Encoding.PEM))
        return key, cert

    trusted_key, trusted_cert = authority('SecureChat Local Classroom CA', 'trusted')
    attacker_key, attacker_cert = authority('Impostor Classroom CA', 'attacker')

    def server_certificate(prefix, issuer_key, issuer_cert, hostname):
        key = _key()
        cert = (
            x509.CertificateBuilder()
            .subject_name(_name(hostname)).issuer_name(issuer_cert.subject)
            .public_key(key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(now - timedelta(days=1))
            .not_valid_after(now + timedelta(days=7))
            .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
            .add_extension(x509.SubjectAlternativeName([x509.DNSName(hostname)]), critical=False)
            .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
            .sign(issuer_key, hashes.SHA256())
        )
        (directory / f'{prefix}.pem').write_bytes(cert.public_bytes(serialization.Encoding.PEM))
        _write_key(directory / f'{prefix}.key', key)

    server_certificate('server', trusted_key, trusted_cert, 'localhost')
    server_certificate('impostor', attacker_key, attacker_cert, 'localhost')
    server_certificate('wronghost', trusted_key, trusted_cert, 'wrong-host.invalid')
    return directory


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else PROJECT / '.certs'
    create_certificates(dest)
    print(f'Generated classroom certificates: {dest}')
    print('Trust stays inside the Python client; do NOT import the CA into Windows Trusted Roots.')
    print('Private keys are local-only and excluded by .gitignore.')
