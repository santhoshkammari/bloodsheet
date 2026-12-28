# Security policy

Bloodsheet opens files from people you do not trust and draws them over a raw X11 socket.
That makes reader bugs worth taking seriously.

## Reporting

Open a private security advisory on GitHub (Security tab → Report a vulnerability), or email the
owner through GitHub. Do not file a public issue for an unfixed vulnerability.

## In scope

- Malformed xlsx, xlsm, xlsb, xls, ods, csv, tsv, json, jsonl and parquet inputs crashing the app
  or reading outside the opened file.
- Clipboard and paste handling (the `BLOODSHEET_PASTE` atom and INCR transfers).
- Anything that executes code or writes files the user did not ask for.

## Out of scope

- The X11 server, the window manager, and the Blood toolchain itself.
- Crashes on files the user created themselves with the app.