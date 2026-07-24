#!/usr/bin/env python3



import sys
from pwn import ELF, process, context





context.log_level = "error"
SUCCESS = b"Access granted\n"





def candidates(binary: str) -> list[bytes]:

    elf = ELF(binary, checksec=False)
    sec = elf.get_section_by_name(".rodata")
    data = sec.data() if sec else b""
    out = []
    for chunk in data.split(b"\x00"):
        if len(chunk) >= 4 and all(0x20 <= c < 0x7F for c in chunk):
            out.append(chunk)
    # try longer/less-generic strings first; dedupe preserving order
    seen, uniq = set(), []
    for c in sorted(out, key=len, reverse=True):
        if c not in seen:
            seen.add(c)
            uniq.append(c)
    return uniq



def accepts(binary: str, guess: bytes) -> bool:
    p = process(binary)
    p.sendline(guess)
    out = p.recvall(timeout=2)
    p.close()
    return out == SUCCESS



def solve(binary: str) -> bytes | None:
    for guess in candidates(binary):
        if accepts(binary, guess):
            return guess
    return None





if __name__ == "__main__":
    binary = sys.argv[1] if len(sys.argv) > 1 else "./crackme"
    password = solve(binary)
    if password is None:
        print("[-] no accepted input found", file=sys.stderr)
        sys.exit(1)
    print(password.decode())
