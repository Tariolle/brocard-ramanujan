"""Generate modular certificate Lean files for Brocard-Ramanujan (8 <= n < 10^6).

This script emits certificate data only and is outside the trusted computing base:
Lean's kernel checks every prime, every witness, every factorial-residue transition,
and the complete interval via ``decide +kernel``.
"""

import math
from pathlib import Path

START_N = 8
STOP_N = 1_000_000
BLOCK_SIZE = 1024
BLOCKS_PER_PART = 24
NUM_PRIMES = 32


def is_prime(n: int) -> bool:
    """Return True if ``n`` is prime by trial division."""
    return all(n % i != 0 for i in range(2, math.isqrt(n) + 1))


def balanced_join(names: list[str]) -> str:
    """Build a balanced binary tree of ``Cert.join`` applications."""
    if len(names) == 1:
        return names[0]
    mid = len(names) // 2
    return f"(.join {balanced_join(names[:mid])} {balanced_join(names[mid:])})"


def main() -> None:
    out_dir = Path("BrocardKernel")
    out_dir.mkdir(exist_ok=True)

    primes = [p for p in range(1_000_003, 1_002_500, 4) if is_prime(p)][:NUM_PRIMES]
    assert len(primes) == NUM_PRIMES

    big_m = math.prod(primes)
    packed_primes = sum(p << (20 * i) for i, p in enumerate(primes))

    base_source = f"""import Init

/- A 25-bit certificate digit selects one of 32 primes by its low five bits.
The next 20 bits give a nonzero square root of the negative of n!+1.
All factorial residues are advanced together modulo the product bigM. -/
namespace BrocardKernel
def bigM : Nat := {big_m}
def mods : Nat := {packed_primes}
def primeFor (w : Nat) : Nat := (mods >>> (w % 32 * 20)) % 1048576
def test (f w : Nat) : Bool :=
  let p := primeFor w
  let a := (w >>> 5) % 1048576
  ((f + 1 + a*a) % p == 0) && (0 < a && a < p)
def scan : Nat → Nat → Nat → Nat → Nat → Bool
  | 0, _, x, _, y => x == y
  | k + 1, n, x, w, y =>
    test x w && scan k (n+1) (x*(n+1) % bigM) (w >>> 25) y

/-- A chain of fully checked segments from initial to final residue.
The end index is excluded. -/
inductive Cert : Nat → Nat → Nat → Nat → Prop
  | chunk (n k x y w : Nat) (ok : scan k n x w y = true) : Cert n (n+k) x y
  | join {{n j k x y z : Nat}} : Cert n j x y → Cert j k y z → Cert n k x z
end BrocardKernel
"""
    (out_dir / "Base.lean").write_text(base_source, encoding="utf-8", newline="\n")

    fact_mod = math.factorial(START_N)
    part_names: list[str] = []
    imports = ""
    part_span = BLOCK_SIZE * BLOCKS_PER_PART

    for part_idx, part_lo in enumerate(range(START_N, STOP_N, part_span)):
        part_hi = min(STOP_N, part_lo + part_span)
        prefix = f"{part_idx:02d}"
        part_start_res = fact_mod

        lines = [
            "import BrocardKernel.Base",
            "set_option maxHeartbeats 0",
            "set_option maxRecDepth 1000000",
            "namespace BrocardKernel",
        ]
        row_names: list[str] = []

        for block_lo in range(part_lo, part_hi, BLOCK_SIZE):
            block_hi = min(part_hi, block_lo + BLOCK_SIZE)
            block_start_res = fact_mod
            word = 0

            for n in range(block_lo, block_hi):
                for prime_idx, p in enumerate(primes):
                    root = pow((-fact_mod - 1) % p, (p + 1) // 4, p)
                    if root and (root * root + fact_mod + 1) % p == 0:
                        break
                else:
                    raise ValueError(f"No quadratic-nonresidue witness found for n={n}")

                word += (prime_idx + 32 * root) << (25 * (n - block_lo))
                fact_mod = (fact_mod * (n + 1)) % big_m

            row_name = f"row{block_lo}"
            row_names.append(row_name)
            lines.append(
                f"private theorem {row_name} : "
                f"Cert {block_lo} {block_hi} {block_start_res} {fact_mod} :=\n"
                f"  Cert.chunk {block_lo} {block_hi - block_lo} "
                f"{block_start_res} {fact_mod} {hex(word)} (by decide +kernel)"
            )

        part_name = f"part{prefix}"
        part_names.append(part_name)
        lines.append(
            f"theorem {part_name} : Cert {part_lo} {part_hi} {part_start_res} {fact_mod} :=\n"
            f"  {balanced_join(row_names)}\n"
            "end BrocardKernel\n"
        )
        (out_dir / f"Part{prefix}.lean").write_text(
            "\n".join(lines), encoding="utf-8", newline="\n"
        )
        imports += f"import BrocardKernel.Part{prefix}\n"

    certificate_source = (
        imports
        + f"""
namespace BrocardKernel
theorem complete : Cert {START_N} {STOP_N} {math.factorial(START_N)} {fact_mod} :=
  {balanced_join(part_names)}
#print axioms complete
end BrocardKernel
"""
    )
    (out_dir / "Certificate.lean").write_text(
        certificate_source, encoding="utf-8", newline="\n"
    )
    print(f"Generated {len(part_names)} parts; final residue {fact_mod}", flush=True)


if __name__ == "__main__":
    main()
