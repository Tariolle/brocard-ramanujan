# A Lean Proof of the Brocard–Ramanujan Conjecture (Erdős #398)

<p align="center">
  <b>[ <a href="https://arxiv.org/abs/2612.26449">arXiv</a> | <a href="https://tariolle.com/brocard/">Website</a> | <a href="https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-18-000178">Palomar</a> ]</b>
</p>

For a natural number `n`, **`n! + 1` is a square exactly when `n` is 4, 5 or 7.**

```lean
Erdos398.erdos_398 : {n | ∃ m, n ! + 1 = m ^ 2} = {4, 5, 7}
```

## How the proof works

**Bounding `n`.** For a solution `n! + 1 = m²` with `n ≥ 15` and `m > 0`, the consecutive integers `X = (m−1)/2` and `Y = (m+1)/2` satisfy `XY = n!/4`. Apply OpenAI’s [spectral height inequality](lean/BrocardBound.lean#L10-L12) to both `(X, Y)` and `(−Y, −X)`. [Adding the bounds](lean/PrimeBook.lean#L120) gives every prime dividing `XY` the same leading coefficient, `0.309 + 0.155 = 0.464`, regardless of how the prime powers split between the factors. An [explicit comparison](lean/BrocardEndpoint.lean#L61) then forces [`n < 1,000,000`](lean/BrocardBound.lean#L15-L16).

**Checking the remaining cases.** For each `8 ≤ n < 1,000,000`, a certificate gives a prime `p ≡ 3 (mod 4)` and a nonzero residue `a` with `n! + 1 ≡ −a² (mod p)`. A square would make `−1` a square modulo `p`, which is impossible. Lean’s kernel [checks the certificate](lean/KernelSound.lean) and [handles `n < 8` directly](lean/KernelSmall.lean).

In an independent Lean proof, [Alex Berish](https://github.com/alex-berish/maths/tree/0e0f23c6a772f68363a1fffc1942779c53d31ef4/brocard-ramanujan) also applies the inequality in both orientations and uses a period-12 weight to handle small prime multiplicities.

## Verification

The [Lean theorem](lean/Erdos398Statement.lean#L5-L14) and its [three equivalent formulations](lean/Erdos398Pure.lean) use only Lean’s three standard axioms (`propext`, `Classical.choice`, `Quot.sound`), with no `sorryAx`, `native_decide` or extra hypotheses.

| Verification | Lean | Details |
| --- | --- | --- |
| [Source replay](lean/replay.py) | 4.34.1 | [Verified revision `72a35d0`](https://github.com/Tariolle/brocard-ramanujan/tree/72a35d0473368e01b87cd0dd2b2bf1409cc1ddaf) · [Recorded axioms](lean/axioms.txt#L41-L55) |
| Erdős Problem a Day | 4.36.0 | [Independent AI-assisted review](https://erdosproblemaday.com/submission/6bvhda) · [Verification bundle](https://github.com/pw/erdosproblemaday-verification/tree/main/398/tariolle-lean-rebuilt) |
| [Palomar Registry](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-18-000178) | 4.36.0 | Lean kernel · `nanoda` · `con-ron` |

Both external checks used the same [self-contained package at `0648262`](https://github.com/Tariolle/brocard-ramanujan/tree/064826230832ae3fdbad50cc0b242df1a528839b), which follows the argument on `main`.

<details>
<summary>Proof history and scope of the checks</summary>

- The [original sieve](https://github.com/Tariolle/brocard-ramanujan/blob/d7b08e3d5ff536f5f39830d547b6eab9cd64aef4/lean/original/Brocard.lean) relied on `native_decide`. The current proof does not import it.
- [`15f52f3`](https://github.com/Tariolle/brocard-ramanujan/commit/15f52f31b3aa42d7d742f93b5c2e710e75a14769) (15 December 2026, 11:08:36 UTC) was the first complete proof in this repository using only the three standard axioms. `leanchecker --fresh -v Erdos398Pure` rechecked its 859 modules with the same Lean kernel, excluding the later statement wrapper.
- Erdős Problem a Day rebuilt the package, checked that the theorem matched the [Formal Conjectures statement](https://github.com/google-deepmind/formal-conjectures/blob/24fc04406e4499e8d972cea132361e7fa540a082/FormalConjectures/ErdosProblems/398.lean), ran `leanchecker --fresh Solution` and independently verified the sieve.
- Palomar registered [version 1](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-18-000178&version=1) on 18 December 2026.

</details>

## Reproducing the proof

Put Python 3.10+ and [Lean 4.34.1](https://github.com/leanprover/lean4/commit/5045d0056413266e57c625dcd7c365b10e377c52) on `PATH`. Use the exact revisions linked below.

- `OAI_LEAN` points to the [`lean/` directory of `openai/math`](https://github.com/openai/math/tree/d8a83e95f2784780115951f4e26343f0de305676/lean). Preserve the original line endings.
- `MATHLIB` points to the [Mathlib checkout](https://github.com/leanprover-community/mathlib4/tree/d13f23b723b8a846827a245b89c10fc7d3f11612). Run `lake exe cache get` there. Replay trusts this cache and its dependencies.

From the repository root, run the full replay.

```sh
python3 lean/replay.py "$OAI_LEAN" "$MATHLIB" --full --jobs=3
```

Check the final statement and its axioms.

```text
'Erdos398.erdos_398' depends on axioms: [propext, Classical.choice, Quot.sound]
erdos_398 : {n | ∃ m, n ! + 1 = m ^ 2} = {4, 5, 7}

860/860 OK Erdos398Statement
Replay complete. Inspect the printed theorem/axiom lists and any explicit hypotheses.
```

<details>
<summary>Replay checks and options</summary>

Replay checks the Lean commit and [806 upstream Git blobs](lean/oai-blobs.txt), [regenerates](lean/make_certificate.py) 43 certificate files with LF line endings and verifies [their SHA-256 hashes](lean/certificate-sha256.txt). The repository includes the [base](lean/BrocardKernel/Base.lean) and [join](lean/BrocardKernel/Certificate.lean) files for inspection. Replay generates the 41 data files on demand.

The full build compiles 860 modules, including 11 application modules, in a temporary directory. Lean checks each certificate chunk with `decide +kernel`, so the generator need not be trusted. `BrocardKernel.complete` uses no axioms.

- `--full --skip-sieve` proves only the large bound.
- `--finite-only` proves only the finite theorem.
- `--keep-temp` retains the compiled `.olean` files for inspection.

Omitting `--full` skips the spectral inequality and the final classification.

</details>

## Additional material

These standalone checks are independent of the Lean build.

- [One interval](notes/one-interval/OneInterval.txt) derives the bound from the two-layer inequality. Run `python3 notes/one-interval/verify.py` to check the constants and sieve through 999,999.
- [Spectral pullback](notes/spectral-pullback/SpectralPullback.txt) gives an alternative reduction. Its [C++ checker](notes/spectral-pullback/finite.cpp) covers `0 ≤ n < 2²⁷` (see §4).

## Citation

```bibtex
@misc{tariolle2026brocard,
  title  = {A {Lean} Proof of the {Brocard-Ramanujan} Conjecture},
  author = {Florent Tariolle},
  year   = {2026},
  eprint = {2612.26449},
  archivePrefix = {arXiv},
  primaryClass = {math.NT},
  url    = {https://arxiv.org/abs/2612.26449}
}
```
