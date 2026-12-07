# Publish to GitHub — after local verification

1. Finish all Windows screenshots and place them in `evidence/`.
2. Check your upload: **do not include `.certs/`, any `*.key` file, passwords, or private messages**.
3. Create a repository named `securechat-tls-mitm-lab` (or your preferred name).
4. Upload source folders `src/`, `scripts/`, `tests/`, `docs/`, `evidence/`, plus `.gitignore`, `requirements.txt`, `README.md`, and `WINDOWS_QUICKSTART.md`.
5. Confirm in your browser that `src/client.py`, `src/server.py`, `tests/test_security.py`, and evidence screenshot filenames exist on the default branch.
6. Only after verification, add real GitHub hyperlinks to corresponding APA figures. Use file-path links, not line-range anchors.

The ZIP is a local package, not an already-published GitHub repository. The desktop client relies on a local CA file generated independently on each computer, so generated certificates are intentionally excluded.
