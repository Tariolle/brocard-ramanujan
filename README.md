# Brocard–Ramanujan · Erdős #398

[**Research note (PDF)**](notes/erdos-398.pdf) · [LaTeX source](notes/erdos-398.tex) · [BibTeX bibliography](notes/erdos-398.bib)

For a natural number `n`, **`n! + 1` is a square exactly when `n` is 4, 5 or 7.**

```lean
Erdos398.erdos_398 : {n | ∃ m, n ! + 1 = m ^ 2} = {4, 5, 7}
```

[Lean declaration at the verified revision `72a35d0`](https://github.com/Tariolle/brocard-ramanujan/blob/72a35d0473368e01b87cd0dd2b2bf1409cc1ddaf/lean/Erdos398Statement.lean#L5-L14) · [Formal Conjectures target](https://github.com/google-deepmind/formal-conjectures/blob/24fc04406e4499e8d972cea132361e7fa540a082/FormalConjectures/ErdosProblems/398.lean) · [Recorded axioms](lean/axioms.txt#L41-L55)

The [factorial cutoff](#how-the-proof-works) comes from applying a spectral height inequality twice, so it no longer matters which factor of `n!/4` contains each prime power. This leaves `n < 1,000,000` for a certificate checked by Lean's kernel.

## Proof history

The first complete Lean proof using only the three standard axioms is recorded in commit [`15f52f3`](https://github.com/Tariolle/brocard-ramanujan/commit/15f52f31b3aa42d7d742f93b5c2e710e75a14769), timestamped 15 December 2026 at 11:08:36 UTC. This is the commit timestamp, not the public release time.

## Reproduce the full proof

Use a checkout of this repository (verified at [`72a35d0`](https://github.com/Tariolle/brocard-ramanujan/tree/72a35d0473368e01b87cd0dd2b2bf1409cc1ddaf); Lean sources are unchanged since) and the following prerequisites:

- Python 3.10+ and Lean **4.34.1** ([`5045d00`](https://github.com/leanprover/lean4/commit/5045d0056413266e57c625dcd7c365b10e377c52)) on `PATH`. Check `lean --version` from the repository root.
- Set `OAI_LEAN` to the [`openai/math` checkout's `lean/` directory](https://github.com/openai/math/tree/d8a83e95f2784780115951f4e26343f0de305676/lean) at `d8a83e95f2784780115951f4e26343f0de305676`. Keep the original line endings.
- Set `MATHLIB` to the [Mathlib checkout](https://github.com/leanprover-community/mathlib4/tree/d13f23b723b8a846827a245b89c10fc7d3f11612). Check that `git rev-parse HEAD` there returns `d13f23b723b8a846827a245b89c10fc7d3f11612`, then run `lake exe cache get` there. The replay uses this cache and its dependencies without independently verifying them.

From this repository's root, run:

```sh
python3 lean/replay.py "$OAI_LEAN" "$MATHLIB" --full --jobs=3
```

Look for these final lines, including the **unconditional** statement and only the three standard axioms:

```text
'Erdos398.erdos_398' depends on axioms: [propext, Classical.choice, Quot.sound]
erdos_398 : {n | ∃ m, n ! + 1 = m ^ 2} = {4, 5, 7}

860/860 OK Erdos398Statement
Replay complete. Inspect the printed theorem/axiom lists and any explicit hypotheses.
```

This is a **source build**. A separate `leanchecker --fresh -v Erdos398Pure` run rechecked the [earlier 859-module proof](https://github.com/Tariolle/brocard-ramanujan/tree/15f52f31b3aa42d7d742f93b5c2e710e75a14769) in a fresh environment using the **same Lean kernel**. It did not cover the later statement wrapper. Palomar verification is pending.

## How the proof works

1. **Large case.** If `n! + 1 = m²` with `n ≥ 15`, then `X = (m−1)/2` and `Y = (m+1)/2` are consecutive, coprime integers with `XY = n!/4`. Apply [OpenAI's cyclic spectral estimate](lean/BrocardBound.lean#L10-L12) to `(X,Y)` and `(-Y,-X)`. [Adding the two bounds](lean/PrimeBook.lean#L120) gives every prime dividing `XY` the same leading coefficient, `0.309 + 0.155 = 0.464`. For `L = log(XY)`, the height term grows like `L/3`, while elementary primorial and central-binomial bounds keep the remaining costs linear in `n`. Since `L` grows like `n log n`, the [explicit comparison](lean/BrocardEndpoint.lean#L61) forces [`n < 1,000,000`](lean/BrocardBound.lean#L15-L16). See §3 of the [note](notes/erdos-398.pdf).
2. **Finite case.** For each `8 ≤ n < 1000000`, a certificate digit selects a prime `p ≡ 3 mod 4` and a nonzero residue `a` with `n! + 1 + a² ≡ 0 mod p`. A square would make `−1` a square modulo `p`. [KernelSound.lean](lean/KernelSound.lean) proves this argument and the correctness of segment joins. [KernelSmall.lean](lean/KernelSmall.lean) covers the remaining indices below 8 and proves the finite exclusion. Lean reduces every certificate chunk with `decide +kernel`; `BrocardKernel.complete` reports **no axioms**. The generator is not trusted to establish any mathematical assertion.

**Related work.** [Alex Berish's contemporaneous Lean proof](https://github.com/alex-berish/maths/blob/0e0f23c6a772f68363a1fffc1942779c53d31ef4/brocard-ramanujan/Derivation.md) ([software DOI](https://doi.org/10.5281/zenodo.25234335)) also uses the cyclic comparison from OpenAI's Beal formalization in both orientations. The estimates for small prime multiplicities differ: Berish sums a period-twelve weight over prime powers to get `n < 49,152`, whereas the primorial and binomial estimates here give `n < 1,000,000`. Neither argument invokes the conclusion of Beal's conjecture.

## Verification details

The three [equivalent formulations](lean/Erdos398Pure.lean) and [statement wrapper](lean/Erdos398Statement.lean) all report the same three axioms, with no extra theorem hypothesis, `sorryAx` or compiler-trusted finite decision.

[Replay](lean/replay.py) checks the Lean version/commit and the [806 upstream Git blobs](lean/oai-blobs.txt), regenerates the certificate with LF line endings via [make_certificate.py](lean/make_certificate.py), checks [all 43 generated file hashes](lean/certificate-sha256.txt) and builds in a temporary directory. The [base](lean/BrocardKernel/Base.lean) and [join](lean/BrocardKernel/Certificate.lean) files are included for inspection; the 41 numbered data files are generated on demand. A full replay compiles 860 modules including 11 application modules (859 modules up through `Erdos398Pure`). Use `--full --skip-sieve` for the large bound alone or `--finite-only` for the finite theorem. Omitting `--full` skips attaching OpenAI's spectral inequality (`BrocardBound`) and the final classification.

The previous [native checkpoint](https://github.com/Tariolle/brocard-ramanujan/tree/d7b08e3d5ff536f5f39830d547b6eab9cd64aef4), including the [original finite sieve](https://github.com/Tariolle/brocard-ramanujan/blob/d7b08e3d5ff536f5f39830d547b6eab9cd64aef4/lean/original/Brocard.lean), remains in Git history. It required one `native_decide` axiom, and is not imported by the current development.

## Mathematical notes and separate finite checks

1. [One interval](notes/one-interval/OneInterval.txt): the paper argument uses the preprint's two-layer inequality. It is not a proof of the underlying preprint. The Lean route uses a related formal interface. Run `python3 notes/one-interval/verify.py` for an independent rational-constant and finite-sieve check through 999,999.
2. [Spectral pullback](notes/spectral-pullback/SpectralPullback.txt): an alternative source-pinned reduction with a higher cutoff. Its [C++ checker](notes/spectral-pullback/finite.cpp) covers `0 ≤ n < 2²⁷`; reproduction commands are in §4. Both notes specify their mathematical inputs.

The finite checks are not by themselves a classification for unbounded n.
