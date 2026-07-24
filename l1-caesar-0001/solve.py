#!/usr/bin/env python3



import sys
from pwn import ELF, process, context





context.log_level = "error"
SUCCESS = b"Access granted\n"
A = ord("a")





def lower_runs(binary: str) -> list[bytes]:
    elf = ELF(binary, checksec=False)
    sec = elf.get_section_by_name(".rodata")
    data = sec.data() if sec else b""
    runs, run = [], bytearray()
    for c in data:
        if A <= c <= A + 25:
            run.append(c)
        else:
            if len(run) >= 4:
                runs.append(bytes(run))
            run = bytearray()
    if len(run) >= 4:
        runs.append(bytes(run))
    return runs



def decrypts(ct: bytes) -> list[bytes]:
    return [bytes(((c - A - s) % 26) + A for c in ct) for s in range(26)]



def accepts(binary: str, guess: bytes) -> bool:
    p = process(binary)
    p.sendline(guess)
    out = p.recvall(timeout=2)
    p.close()
    return out == SUCCESS



def solve(binary: str) -> bytes | None:
    for ct in lower_runs(binary):
        for guess in decrypts(ct):
            if accepts(binary, guess):
                return guess
    return None





if __name__ == "__main__":
    binary = sys.argv[1] if len(sys.argv) > 1 else "./crackme"
    r = solve(binary)
    if r is None:
        print("[-] no accepted input found", file=sys.stderr)
        sys.exit(1)
    print(r.decode())
