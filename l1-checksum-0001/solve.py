#!/usr/bin/env python3



import sys
from pwn import process, context





context.log_level = "error"
SUCCESS = b"Access granted\n"





def craft(target: int = 1000, length: int = 10) -> bytes | None:
    lo, hi = 0x21, 0x7E                # printable range
    b = [lo] * length
    s = lo * length
    for i in range(length):
        if s >= target:
            break
        add = min(hi - lo, target - s)
        b[i] += add
        s += add
    return bytes(b) if s == target else None



def accepts(binary: str, guess: bytes) -> bool:
    p = process(binary)
    p.sendline(guess)
    out = p.recvall(timeout=2)
    p.close()
    return out == SUCCESS





if __name__ == "__main__":
    binary = sys.argv[1] if len(sys.argv) > 1 else "./crackme"
    g = craft()
    if g and accepts(binary, g):
        print(g.decode())
    else:
        print("[-] no satisfying input constructed", file=sys.stderr)
        sys.exit(1)
