"""
show_token.py - prints the header and claims of the JWT saved by curl.

Usage:
    curl.exe -c cookies.txt ...login...
    python show_token.py cookies.txt

A JWT is only SIGNED, not encrypted: anyone who has the token can read this
information. The signature only proves that nobody changed it.
"""
import sys

import jwt


def read_token(path: str) -> str:
    with open(path, encoding="utf-8") as cookie_file:
        for line in cookie_file:
            line = line.strip()
            if line.startswith("#HttpOnly_"):
                line = line[len("#HttpOnly_"):]
            elif line.startswith("#") or not line:
                continue
            parts = line.split()
            if len(parts) >= 7 and parts[5] == "token":
                return parts[6]
    raise SystemExit("No 'token' cookie found in " + path)


if len(sys.argv) != 2:
    raise SystemExit("Usage: python show_token.py cookies.txt")

token = read_token(sys.argv[1])
print("Header:", jwt.get_unverified_header(token))
print("Claims:", jwt.decode(token, options={"verify_signature": False}))
