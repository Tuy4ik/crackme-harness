#!/usr/bin/env python3



import sys
from pwn import ELF, process, context





context.log_level = "error"
SUCCESS = b"Access granted\n"





def candidates(binary: str) -> list[bytes]:

    elf = ELF(binary, checksec=False)
    sec = elf.get_section_by_name(".rodata")
    data = sec.data() if sec else b""
    cands: set[bytes] = set()
    for k in range(256):
        x = bytes(b ^ k for b in data)
        n = len(x)
        for i in range(n):
            if not (0x20 <= x[i] < 0x7F):
                continue
            j = i
            while j < n and 0x20 <= x[j] < 0x7F:
                j += 1
                if 4 <= (j - i) <= 32:
                    cands.add(x[i:j])
    return sorted(cands, key=len, reverse=True)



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
    r = solve(binary)
    if r is None:
        print("[-] no accepted input found", file=sys.stderr)
        sys.exit(1)
    print(r.decode())
