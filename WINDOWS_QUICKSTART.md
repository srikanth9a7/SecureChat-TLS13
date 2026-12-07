# Windows / VS Code Quick Start — Capture Your Own Screenshots

Do these steps on **your own computer** so your screenshots show genuine local execution rather than generated or simulated screenshots.

## 1. Extract and open

Extract `SecureChat_TLS_MITM_Lab_GitHub_Ready.zip` to a folder such as your Documents folder. Open the **SecureChat_TLS_MITM_Lab** folder in VS Code via File → Open Folder. Open Terminal → New Terminal and choose PowerShell.

## 2. Install and generate local certificates

```powershell
py -3 --version
py -3 -m pip install -r requirements.txt
py -3 scripts/generate_certificates.py
```

The generator should report temporary certificates and remind you not to install the CA in Windows Trusted Roots. If `py` is unavailable, try `python` instead. If pip fails, capture the full error and stop there.

## 3. Run the TLS server

Open a second terminal (or use your existing terminal) and execute:

```powershell
py -3 -m src.server
```

Expected: `[SecureChat] LISTENING on localhost:8765`. Keep this terminal running while using the chat.

## 4. Open the interface

In another VS Code terminal:

```powershell
py -3 -m src.app
```

You will see Maya on the left and Noah on the right. Send `Hello Noah, this connection uses TLS 1.3.` from Maya and a different reply from Noah. In the upper right, the interface should display `Verified certificate | TLSv1.3` after checking the server. Take a screenshot showing **both messages and this status**.

Messages stay in memory only; they disappear when the server restarts.

## 5. Run and capture automated tests

In a third terminal:

```powershell
py -3 -m unittest discover -s tests -v
```

Expected: eight tests each marked `ok`, followed by `Ran 8 tests` and `OK`.

To save the actual output to a local text file (PowerShell):

```powershell
py -3 -m unittest discover -s tests -v 2>&1 | Tee-Object -FilePath evidence\security_tests_windows.txt
```

## 6. Capture the MITM demonstration

```powershell
py -3 -m scripts.mitm_demonstration
```

Expected: valid TLS connection succeeds while the impostor CA, wrong hostname, and TLS 1.2-only server are rejected. Save output (optional):

```powershell
py -3 -m scripts.mitm_demonstration 2>&1 | Tee-Object -FilePath evidence\mitm_results_windows.txt
```

## 7. Save screenshots to `evidence` using Windows + Shift + S

Suggested filenames:

1. `01_Certificates_Created.png` — VS Code terminal after certificate generation (DO NOT show private key contents)
2. `02_TLS_Server_Started.png` — server console showing localhost and TLS 1.3
3. `03_Real_SecureChat_Messages.png` — both Maya and Noah messages with TLSv1.3 status
4. `04_Eight_Security_Tests.png` — terminal showing eight passing tests
5. `05_MITM_Attacks_Blocked.png` — terminal showing four test scenarios
6. `06_TLS_Client_Code.png` — `src/client.py` certificate validation snippet visible in VS Code
7. `07_TLS_Server_Code.png` — `src/server.py` secure TLS config snippet
8. `08_MITM_Test_Code.png` — `tests/test_security.py` impostor and hostname test snippets

You may capture more than eight if relevant. Use the original Windows PNGs rather than redesigning or fabricating output screenshots.

## 8. GitHub and APA report

Once the project works locally, create a new GitHub repository such as `securechat-tls-mitm-lab`, upload the source and your evidence PNGs, and share its actual URL. GitHub links should reference verified files (e.g., `src/client.py`), not guessed line numbers. The APA report can then include your exact code/output screenshots and short explanations, one figure at a time. Do **not** write a “Note.” line beneath each code screenshot.

### Important safety reminder

The `.certs` folder contains private keys and must **never** be uploaded or shared. This project runs only on localhost. Don't expose it to the public internet or use it for real messages or passwords.
