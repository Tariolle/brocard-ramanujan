"""Independent, local replay of the Brocard-Ramanujan Lean 4 proof.

No network operations are performed.

Usage:
    python3 lean/replay.py OPENAI_MATH_LEAN_DIR MATHLIB_DIR [--jobs=3] [--full]

Provide Lean 4.34.1 on PATH and a standard pinned Mathlib ``.lake/build`` with
its dependency ``.olean`` cache. Compiles all required sources into a fresh
temporary directory without modifying either repository.
"""

import argparse
import concurrent.futures as cf
import contextlib
import hashlib
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

LEAN_VERSION = "4.34.1"
LEAN_COMMIT = "5045d0056413266e57c625dcd7c365b10e377c52"
IMPORT_RE = re.compile(
    r"^(?:(?:public|private|meta) )*import (?:all )?([A-Za-z0-9._]+)",
    re.MULTILINE,
)


def git_blob_sha1(data: bytes) -> str:
    """Compute the Git blob SHA-1 hex digest of ``data``."""
    header = f"blob {len(data)}\0".encode()
    return hashlib.sha1(header + data).hexdigest()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("oai", type=Path, help="Path to pinned openai/math lean/ directory.")
    parser.add_argument("mathlib", type=Path, help="Path to pinned mathlib4 checkout.")
    parser.add_argument("--jobs", type=int, default=3, help="Number of parallel Lean workers.")
    parser.add_argument(
        "--full",
        action="store_true",
        help="Attach OpenAI's spectral inequality and build the full classification.",
    )
    parser.add_argument(
        "--skip-sieve",
        action="store_true",
        help="Replay the large bound only (skip the finite certificate).",
    )
    parser.add_argument(
        "--finite-only",
        action="store_true",
        help="Replay only the independent kernel-checked finite theorem.",
    )
    parser.add_argument(
        "--keep-temp",
        action="store_true",
        help="Retain the temporary build directory on exit (e.g., for leanchecker).",
    )
    parser.add_argument(
        "--print-mathlib-roots",
        action="store_true",
        help="Print the sorted list of imported Mathlib root modules and exit.",
    )
    args = parser.parse_args()
    if args.finite_only and (args.full or args.skip_sieve):
        parser.error("Do not combine --finite-only with --full or --skip-sieve.")
    return args


def regenerate_certificate(lean_dir: Path) -> dict[str, bytes]:
    """Run ``make_certificate.py`` in a temp dir and verify all 43 SHA-256 digests."""
    manifest_lines = (lean_dir / "certificate-sha256.txt").read_text().splitlines()
    expected_hashes = {path: digest for digest, path in (line.split() for line in manifest_lines)}

    generated: dict[str, bytes] = {}
    with tempfile.TemporaryDirectory(prefix="brocard398-data-") as tmp_dir:
        subprocess.run(
            [sys.executable, str(lean_dir / "make_certificate.py")],
            cwd=tmp_dir,
            check=True,
            stdout=subprocess.DEVNULL,
        )
        for rel_path, expected_sha in expected_hashes.items():
            raw = (Path(tmp_dir) / rel_path).read_bytes()
            if hashlib.sha256(raw).hexdigest() != expected_sha:
                raise ValueError(f"Certificate hash mismatch: {rel_path}")
            generated[rel_path] = raw
    return generated


@contextlib.contextmanager
def build_workspace(keep_temp: bool):
    """Yield a fresh temporary build directory, deleting it on exit unless ``keep_temp``."""
    if keep_temp:
        path = Path(tempfile.mkdtemp(prefix="brocard398-"))
        yield path
    else:
        with tempfile.TemporaryDirectory(prefix="brocard398-") as tmp_dir:
            yield Path(tmp_dir)


def main() -> None:
    args = parse_args()
    lean_dir = Path(__file__).resolve().parent

    proof_modules = (
        []
        if args.finite_only
        else [
            "LowJets",
            "HeightBridge",
            "PrimeBook",
            "LargeReduce",
            "BrocardEndpoint",
            "Conditional",
        ]
    )

    generated: dict[str, bytes] = {}
    if not args.skip_sieve:
        proof_modules.extend(["KernelSound", "KernelSmall"])
        generated = regenerate_certificate(lean_dir)

    if args.full:
        if not (lean_dir / "BrocardBound.lean").exists():
            raise SystemExit(
                "Conditional checkpoint only; no full top-level attachment in this ZIP."
            )
        proof_modules.append("BrocardBound")
        if not args.skip_sieve:
            proof_modules.extend(["Erdos398Pure", "Erdos398Statement"])

    pin_lines = (lean_dir / "oai-blobs.txt").read_text().splitlines()
    oai_pins = {rel_path: oid for oid, rel_path in (line.split() for line in pin_lines)}

    oai_dir = args.oai.resolve()
    mathlib_dir = args.mathlib.resolve()

    sources: dict[str, bytes] = {}
    deps: dict[str, list[str]] = {}
    mathlib_roots: set[str] = set()

    def discover(module: str) -> None:
        if module in deps:
            return
        if module.startswith("Mathlib."):
            mathlib_roots.add(module)
            return
        if not module.startswith(("OAI.", "BrocardKernel.")) and module not in proof_modules:
            return

        rel_path = module.replace(".", "/") + ".lean"
        if module.startswith("BrocardKernel."):
            data = generated[rel_path]
        elif module.startswith("OAI."):
            data = (oai_dir / rel_path).read_bytes()
            if git_blob_sha1(data) != oai_pins.get(rel_path):
                raise ValueError(f"Unexpected source: {rel_path}")
        else:
            data = (lean_dir / rel_path).read_bytes()

        sources[rel_path] = data
        deps[module] = IMPORT_RE.findall(data.decode())
        for imported in deps[module]:
            discover(imported)

    for module in proof_modules:
        discover(module)

    if args.print_mathlib_roots:
        print(*sorted(mathlib_roots), sep="\n")
        return

    version_output = subprocess.check_output(["lean", "--version"], text=True)
    print(version_output, flush=True)
    if LEAN_VERSION not in version_output or LEAN_COMMIT not in version_output:
        raise SystemExit("Lean pin mismatch")

    oai_count = len(deps) - len(proof_modules) - len(generated)
    print(
        f"Pinned sources: {oai_count} OAI modules, {len(mathlib_roots)} Mathlib roots",
        flush=True,
    )

    with build_workspace(args.keep_temp) as root:
        for rel_path, data in sources.items():
            dest = root / rel_path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)

        env = os.environ.copy()
        package_dirs = [mathlib_dir] + sorted((mathlib_dir / ".lake/packages").iterdir())
        lib_paths = [root] + [pkg / ".lake/build/lib/lean" for pkg in package_dirs]
        env["LEAN_PATH"] = os.pathsep.join(map(str, lib_paths))

        def build(module: str) -> None:
            stem = module.replace(".", "/")
            proc = subprocess.run(
                [
                    "lean",
                    "-j2",
                    "-s65536",
                    "-DautoImplicit=false",
                    "-o",
                    f"{stem}.olean",
                    f"{stem}.lean",
                ],
                cwd=root,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
            if (
                proc.returncode != 0
                or "sorryAx" in proc.stdout
                or "_native.native_decide" in proc.stdout
            ):
                print(module, proc.stdout, flush=True)
                raise RuntimeError(f"Lean failure: {module}")
            if module in proof_modules or module == "BrocardKernel.Certificate":
                print(proc.stdout, flush=True)

        with cf.ThreadPoolExecutor(max_workers=args.jobs) as pool:
            done: set[str] = set()
            running: dict[str, cf.Future[None]] = {}
            while len(done) < len(deps):
                for module in deps:
                    if (
                        module not in running
                        and module not in done
                        and all(imp not in deps or imp in done for imp in deps[module])
                    ):
                        running[module] = pool.submit(build, module)
                if not running:
                    raise ValueError("Cyclic import?")
                completed, _ = cf.wait(running.values(), return_when=cf.FIRST_COMPLETED)
                for future in completed:
                    module = next(m for m, f in running.items() if f is future)
                    future.result()
                    done.add(module)
                    del running[module]
                    print(f"{len(done)}/{len(deps)} OK {module}", flush=True)

        if args.keep_temp:
            print(f"Kept temporary build directory: {root}", flush=True)

    print("Replay complete. Inspect the printed theorem/axiom lists and any explicit hypotheses.")


if __name__ == "__main__":
    main()
