# SecureChat Lab: Verified TLS Messaging and MITM Defenses

An original **WhatsApp-inspired classroom messaging application** for a Secure Software Development assignment. It is **not affiliated with WhatsApp or Meta** and does **not** implement WhatsApp's Signal Protocol or end-to-end encryption.

Two demo participants, **Maya** and **Noah**, send short messages through a locally running **TLS 1.3 server**. The Python client validates the server's certificate against an explicit temporary classroom certificate authority and verifies the hostname. Security exercises demonstrate that an impostor CA, incorrect hostname, and an obsolete TLS protocol fail to connect.

## Project features

- Two-panel desktop chat application written with Python Tkinter. Both panels connect independently through the verified TLS client.
- TLS 1.3 server bound **only to `127.0.0.1`**.
- Certificate chain verification **and** hostname verification; no `CERT_NONE` and no `check_hostname=False`.
- UUIDv4 nonce and timestamp validation to discourage accidental / repeated message submissions.
- In-memory messages only, no real personal information, third-party APIs, or persistent chat database.
- Eight automated tests plus a human-readable MITM test demonstration.
- Self-contained source files and pseudocode for the APA assignment.

## Windows setup with VS Code

See **[WINDOWS_QUICKSTART.md](WINDOWS_QUICKSTART.md)** for the detailed process and exact screenshot list.

From a PowerShell terminal in the extracted project directory:

```powershell
py -3 --version
py -3 -m pip install -r requirements.txt
py -3 scripts/generate_certificates.py
```

**Terminal A — server (leave this running):**

```powershell
py -3 -m src.server
```

**Terminal B — desktop application:**

```powershell
py -3 -m src.app
```

**Terminal C — evidence:**

```powershell
py -3 -m unittest discover -s tests -v
py -3 -m scripts.mitm_demonstration
```

If `py` is unavailable, use the installed `python` executable instead. Python 3.11+ is recommended.

**No system-wide certificate installation is needed.** The certificate generator uses `cryptography` to write temporary local certificates into `.certs/`, which is Git-ignored. Do **not** import the CA into the Windows Trusted Root store.

## Security test scenarios

| Test | Expected behavior |
|---|---|
| Real TLS 1.3 client and server | Accepted |
| Two demo participants exchanging a message | Accepted |
| Impostor certificate signed by untrusted authority | Rejected |
| Certificate names wrong hostname | Rejected |
| TLS 1.2-only connection | Rejected |
| Reused UUIDv4 nonce | Rejected |
| Very old timestamp | Rejected |
| Overlong message | Rejected |

## Assignment mapping

| Grading section | Source files |
|---|---|
| Secure online communication pseudocode (20) | `docs/pseudocode_tls.txt`, `docs/pseudocode_mitm.txt` |
| TLS communication implementation (50) | `src/client.py`, `src/server.py`, `scripts/generate_certificates.py` |
| MITM attack prevention (30) | `tests/test_security.py`, `scripts/mitm_demonstration.py` |

## Boundaries

This demonstrates **authenticated encryption between each client and the server**, not end-to-end encryption. Maya and Noah are labels, not authenticated accounts; users in this teaching demo can impersonate either label. Local keys are generated for instruction, not issued by a public CA. There is no persistent user database, rate-limiting, production audit monitoring, forward-secret key lifecycle policy, or deployment-hardening. Successful tests confirm the illustrated scenarios only, not comprehensive protection against all MITM or replay attacks.

## References for the paper

TLS 1.3 standard: Rescorla, E. (2018). *The Transport Layer Security (TLS) Protocol Version 1.3* (RFC 8446). RFC Editor. https://doi.org/10.17487/RFC8446

NIST TLS guidance: McKay, K., & Cooper, D. (2019). *Guidelines for the Selection, Configuration, and Use of Transport Layer Security (TLS) Implementations* (NIST SP 800-52 Rev. 2). https://doi.org/10.6028/NIST.SP.800-52r2
