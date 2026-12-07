# APA 7 report outline, to complete after taking REAL local screenshots

Suggested report title: *SecureChat: A TLS 1.3 Messaging Demonstration and Man-in-the-Middle Attack Prevention*

Use an APA 7 student title page; 12-point Times New Roman, double-spaced narrative, one-inch margins, page numbers; citations and references. Code screenshots may be more compact than narrative prose as image figures. Make the screenshots white-background if taken from VS Code by switching your editor theme to Light before capturing the code; actual desktop output can retain its app colors.

1. Secure communication problem and the project boundaries: chat app inspired by an established messaging use case, but not affiliated with WhatsApp.
2. Pseudocode (20 points): `docs/pseudocode_tls.txt`, `docs/pseudocode_mitm.txt`; describe each step.
3. TLS (50 points): explain CA, certificate path validation, hostname checks, TLS 1.3 minimum, and actual client/server results. Insert local screenshot #3 and code screenshots #6 and #7.
4. MITM protection (30 points): explain untrusted CA, wrong-host certificate, TLS downgrade and nonce test. Insert local screenshot #5 and test code screenshot #8.
5. Testing and limitations: copy only actual outcomes from local screenshots #4 and #5; state that there is no end-to-end encryption or account verification.
6. APA references to RFC 8446 and NIST SP 800-52 Rev. 2, plus other sources actually used.

Don't add “Note.” paragraphs under the screenshots if your instructor doesn't want them. Keep explanations in the prose immediately before or after each screenshot, and use factual figure captions.
