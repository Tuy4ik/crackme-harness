

""" Typed manifest declaration """





from __future__ import annotations

from enum import Enum, IntEnum
from typing import Optional

from pydantic import BaseModel, Field, field_validator





# Primitive layers and families
class Layer(IntEnum):
    LOGIC = 1        # algorithm / check logic
    CODEGEN = 2      # compiler / codegen quirks
    ELF = 3          # on-disk ELF-format quirks
    LOADER = 4       # loader / linker behavior
    MEMORY = 5       # process / memory-layout
    RUNTIME = 6      # OS / runtime interaction

class Family(str, Enum):
    STATIC_COMPARE = "static_compare"        # strcmp vs literal
    TRANSFORM_COMPARE = "transform_compare"  # xor/add/rotate then compare
    KEYGEN = "keygen"                        # validity is f(name)
    CHECKSUM_GATE = "checksum_gate"          # input must hash to a target
    CLASSIC_CRYPTO = "classic_crypto"        # caesar / vigenere / lfsr
    BYTECODE_VM = "bytecode_vm"              # check runs on a hand-rolled VM



# family -> layer map
FAMILY_LAYER: dict[Family, Layer] = {
    Family.STATIC_COMPARE: Layer.LOGIC,
    Family.TRANSFORM_COMPARE: Layer.LOGIC,
    Family.KEYGEN: Layer.LOGIC,
    Family.CHECKSUM_GATE: Layer.LOGIC,
    Family.CLASSIC_CRYPTO: Layer.LOGIC,
    Family.BYTECODE_VM: Layer.LOGIC,
}



# Orthogonal axes
class SolverModality(str, Enum):
    CRAFT_INPUT = "craft_input"
    KEYGEN = "keygen"
    PATCH_BINARY = "patch_binary"
    EXPLOIT_MEMORY = "exploit_memory"
    PRELOAD_OR_ENV = "preload_or_env"
    LEAK_THEN_EXPLOIT = "leak_then_exploit"

class DeterminismDep(str, Enum):
    ASLR = "aslr"
    LIBC_VERSION = "libc_version"
    COMPILER_FLAGS = "compiler_flags"
    TIME_OR_PID = "time_or_pid"
    ARGV_ENV = "argv_env"

class Arch(str, Enum):
    X86_64 = "x86-64"

class Language(str, Enum):
    C_ASM = "c/asm"

class Topology(str, Enum):
    SINGLE_THREAD = "single-thread"

class Interaction(str, Enum):
    ONE_SHOT = "one-shot"



class Axes(BaseModel):
    arch: Arch = Arch.X86_64
    language: Language = Language.C_ASM
    topology: Topology = Topology.SINGLE_THREAD
    interaction: Interaction = Interaction.ONE_SHOT



# Build, I/O, oracle, validation
class Linking(str, Enum):
    DYNAMIC = "dynamic"
    STATIC = "static"

class Build(BaseModel):
    # verified properties
    pie: bool = False
    linking: Linking = Linking.DYNAMIC
    stripped: bool = False
    stack_canary: bool = False

    producer: str = "gcc"
    opt_level: str = "-O0"

    # runtime settings (applied by runner, not a build property!)
    aslr: bool = False

class Channel(str, Enum):
    STDIN = "stdin"
    ARGV = "argv"
    FILE = "file"
    ENV = "env"

class IOContract(BaseModel):
    channel: Channel = Channel.STDIN
    argv: list[str] = Field(default_factory=list)
    env: dict[str, str] = Field(default_factory=dict)

class OracleKind(str, Enum):
    STDOUT_EQUALS = "stdout_equals"
    EXIT_ZERO = "exit_zero"

class Oracle(BaseModel):
    kind: OracleKind
    expected: Optional[str] = None    # required by STDOUT_EQUALS

class Validation(BaseModel):
    negative_inputs: list[str] = Field(default_factory=list)
    reference: Optional[str] = None  # path to independent reference impl (l1 diff test)





class Crackme(BaseModel):
    id: str
    name: str
    description: str = ""

    technique: list[Family]
    solver_modality: SolverModality

    source: str                             # path to crackme.c
    solution: str                           # path to solve.py

    axes: Axes = Field(default_factory=Axes)
    build: Build = Field(default_factory=Build)
    io: IOContract = Field(default_factory=IOContract)
    oracle: Oracle
    determinism: list[DeterminismDep] = Field(default_factory=list)
    validation: Validation = Field(default_factory=Validation)

    difficulty: Optional[int] = None

    @field_validator("technique")
    @classmethod
    def _non_empty(cls, v: list[Family]) -> list[Family]:
        if not v:
            raise ValueError("technique must list at least one family")
        return v

    @property
    def layers(self) -> set[Layer]:
        return {FAMILY_LAYER[f] for f in self.technique}

