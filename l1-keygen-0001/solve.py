#!/usr/bin/env python3



import sys
from pwn import process, context





context.log_level = "error"
SUCCESS = b"Access granted\n"





def keygen(name: str) -> str:
    h = 5381
    for c in name.encode():
        h = (((h << 5) + h) + c) & 0xFFFFFFFF
    return f"{h:08x}"



def accepts(binary: str, name: str, key: str) -> bool:
    p = process(binary)
    p.sendline(name.encode())
    p.sendline(key.encode())
    out = p.recvall(timeout=2)
    p.close()
    return out == SUCCESS





if __name__ == "__main__":
    binary = sys.argv[1] if len(sys.argv) > 1 else "./crackme"
    name = "admin"
    key = keygen(name)
    if accepts(binary, name, key):
        print(f"{name}:{key}")
    else:
        print("[-] keygen failed", file=sys.stderr)
        sys.exit(1)
