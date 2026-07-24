#!/usr/bin/env python3


from __future__ import annotations

import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from manifest import Build, Crackme, Oracle, OracleKind







@dataclass
class Observation:
    stdout: bytes
    stderr: bytes
    exit_code: int



def execute(binary: Path, stdin: bytes, cwd: Path, timeout: float = 5.0) -> Observation:
	
    p = subprocess.run([f"./{binary.name}"], input=stdin, cwd=str(cwd),
                       capture_output=True, timeout=timeout)
    return Observation(p.stdout, p.stderr, p.returncode)





# oracle
def oracle_fires(obs: Observation, oracle: Oracle) -> bool:
	
    if oracle.kind == OracleKind.STDOUT_EQUALS:
        return obs.stdout == (oracle.expected or "").encode()
    if oracle.kind == OracleKind.EXIT_ZERO:
        return obs.exit_code == 0
        
    raise ValueError(f"unhandled oracle kind: {oracle.kind}")





# builder
def build(crackme_dir: Path, timeout: float = 30.0) -> Path:
    subprocess.run(["make", "-C", str(crackme_dir)],
                   check=True, capture_output=True, timeout=timeout)
    binary = crackme_dir / "crackme"
    if not binary.exists():
        raise FileNotFoundError("make did not produce ./crackme")
    return binary



def verify_properties(binary: Path, decl: Build) -> list[str]:

    data = binary.read_bytes()
    out: list[str] = []

    # e_type at offset 16 (u16 LE): 2 = ET_EXEC (no-PIE), 3 = ET_DYN (PIE)
    is_pie = int.from_bytes(data[16:18], "little") == 3
    if is_pie != decl.pie:
        out.append(f"pie: manifest={decl.pie} artifact={is_pie}")

    # nm returns non-zero/"no symbols" on a stripped binary
    is_stripped = subprocess.run(["nm", str(binary)], capture_output=True).returncode != 0
    if is_stripped != decl.stripped:
        out.append(f"stripped: manifest={decl.stripped} artifact={is_stripped}")

    return out





# validation
def run_solver(crackme_dir: Path, timeout: float = 60.0) -> tuple[bool, str]:
    p = subprocess.run([sys.executable, "solve.py", "./crackme"],
                       cwd=str(crackme_dir), capture_output=True, timeout=timeout)
    return p.returncode == 0, p.stdout.decode(errors="replace").strip()



def check_negatives(binary: Path, cwd: Path, negatives: list[str],
                    oracle: Oracle) -> list[str]:
    leaks = []
    for n in negatives:
        obs = execute(binary, (n + "\n").encode(), cwd)
        if oracle_fires(obs, oracle):
            leaks.append(n)
    return leaks





@dataclass
class Result:
    id: str
    ok: bool
    detail: str



def run_one(crackme_dir: Path) -> Result:
    mani = Crackme(**json.loads((crackme_dir / "manifest.json").read_text()))

    try:
        binary = build(crackme_dir)
    except Exception as e:
        return Result(mani.id, False, f"build FAILED: {e}")

    props = verify_properties(binary, mani.build)
    solved, recovered = run_solver(crackme_dir)
    leaks = check_negatives(binary, crackme_dir, mani.validation.negative_inputs, mani.oracle)

    ok = not props and solved and not leaks
    detail = " | ".join([
        "build=ok",
        "props=ok" if not props else f"props={props}",
        f"solve=ok({recovered})" if solved else "solve=FAIL",
        "neg=ok" if not leaks else f"neg=LEAK{leaks}",
    ])
    return Result(mani.id, ok, detail)







def main(argv: list[str]) -> int:
    args = argv[1:]
    if not args:
        print("usage: runner.py <crackme_dir> | --all [crackmes_root]", file=sys.stderr)
        return 2

    if args[0] == "--all":
        root = Path(args[1]) if len(args) > 1 else Path("crackmes")
        dirs = sorted(d for d in root.iterdir() if (d / "manifest.json").exists())
    else:
        dirs = [Path(args[0])]

    results = [run_one(d) for d in dirs]
    for r in results:
        print(f"[{'PASS' if r.ok else 'FAIL'}] {r.id:20} {r.detail}")
    allpass = all(r.ok for r in results)
    print("\nOVERALL:", "PASS" if allpass else "FAIL")
    return 0 if allpass else 1





if __name__ == "__main__":
    sys.exit(main(sys.argv))
