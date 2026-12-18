# A Lean Proof of the Brocard–Ramanujan Conjecture (Erdős #398)

[**Paper (arXiv)**](https://arxiv.org/abs/2612.26449) · [**Palomar registration**](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-18-000178&version=1) · [LaTeX source](notes/erdos-398.tex) · [BibTeX bibliography](notes/erdos-398.bib)

For a natural number `n`, **`n! + 1` is a square exactly when `n` is 4, 5 or 7.**

```lean
Erdos398.erdos_398 : {n | ∃ m, n ! + 1 = m ^ 2} = {4, 5, 7}
```

[Lean declaration at the verified revision `72a35d0`](https://github.com/Tariolle/brocard-ramanujan/blob/72a35d0473368e01b87cd0dd2b2bf1409cc1ddaf/lean/Erdos398Statement.lean#L5-L14) · [Formal Conjectures target](https://github.com/google-deepmind/formal-conjectures/blob/24fc04406e4499e8d972cea132361e7fa540a082/FormalConjectures/ErdosProblems/398.lean) · [Recorded axioms](lean/axioms.txt#L41-L55)

The [factorial cutoff](#how-the-proof-works) comes from applying a spectral height inequality twice to a solution `n! + 1 = m²`, so it no longer matters how prime powers split between `(m−1)/2` and `(m+1)/2`. This leaves `n < 1,000,000` for a certificate checked by Lean's kernel.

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

This is a **source build**. A separate `leanchecker --fresh -v Erdos398Pure` run rechecked the [earlier 859-module proof](https://github.com/Tariolle/brocard-ramanujan/tree/15f52f31b3aa42d7d742f93b5c2e710e75a14769) in a fresh environment using the **same Lean kernel**. It did not cover the later statement wrapper.

## How the proof works

1. **Large case.** If `n! + 1 = m²` with `n ≥ 15` and `m > 0`, then `X = (m−1)/2` and `Y = (m+1)/2` are consecutive, coprime integers with `XY = n!/4`. Apply the [cyclic spectral estimate](lean/BrocardBound.lean#L10-L12) from OpenAI's `openai/math` library to `(X,Y)` and `(-Y,-X)`. [Adding the two bounds](lean/PrimeBook.lean#L120) gives every prime dividing `XY` the same leading coefficient, `0.309 + 0.155 = 0.464`. For `L = log(XY)`, the height term grows like `L/3`, while elementary primorial and central-binomial bounds keep the remaining costs linear in `n`. Since `L` grows like `n log n`, the [explicit comparison](lean/BrocardEndpoint.lean#L61) forces [`n < 1,000,000`](lean/BrocardBound.lean#L15-L16). See §§2–3 of the [paper](https://arxiv.org/abs/2612.26449).
2. **Finite case.** For each `8 ≤ n < 1,000,000`, a certificate digit selects a prime `p ≡ 3 mod 4` and a nonzero residue `a` with `n! + 1 + a² ≡ 0 mod p`. A square would make `−1` a square modulo `p`. [KernelSound.lean](lean/KernelSound.lean) proves this argument and the correctness of segment joins. [KernelSmall.lean](lean/KernelSmall.lean) covers the remaining indices below 8 and proves the finite exclusion. Lean reduces every certificate chunk with `decide +kernel`; `BrocardKernel.complete` reports **no axioms**. The generator is not trusted to establish any mathematical assertion. See §4 of the [paper](https://arxiv.org/abs/2612.26449).

**Note.** After this formalization was completed, we became aware of an independent, contemporaneous Lean 4 proof by [Alex Berish](https://github.com/alex-berish/maths/tree/0e0f23c6a772f68363a1fffc1942779c53d31ef4/brocard-ramanujan), which also applies the two-orientation cyclic comparison while treating small prime multiplicities via a period-12 weight over prime powers.

## Verification details

The three [equivalent formulations](lean/Erdos398Pure.lean) and [statement wrapper](lean/Erdos398Statement.lean) all report the same three axioms, with no `sorryAx`, no `native_decide`, and no extra hypothesis.

[Replay](lean/replay.py) checks the Lean version/commit and the [806 upstream Git blobs](lean/oai-blobs.txt), regenerates all 43 certificate files with LF line endings via [make_certificate.py](lean/make_certificate.py) (the [base](lean/BrocardKernel/Base.lean) and [join](lean/BrocardKernel/Certificate.lean) files included here for inspection plus 41 numbered data files generated on demand), checks [their SHA-256 hashes](lean/certificate-sha256.txt), and builds in a temporary directory. A full replay compiles 860 modules including 11 application modules (859 modules up through `Erdos398Pure`). Use `--full --skip-sieve` for the large bound alone, `--finite-only` for the finite theorem, or `--keep-temp` to retain the compiled `.olean` directory (e.g. for `leanchecker`). Omitting `--full` skips attaching the spectral inequality (`BrocardBound`) and the final classification.

The first complete Lean proof using only the three standard axioms was committed in [`15f52f3`](https://github.com/Tariolle/brocard-ramanujan/commit/15f52f31b3aa42d7d742f93b5c2e710e75a14769) (15 December 2026, 11:08:36 UTC). The earlier [native checkpoint](https://github.com/Tariolle/brocard-ramanujan/tree/d7b08e3d5ff536f5f39830d547b6eab9cd64aef4), including the [original finite sieve](https://github.com/Tariolle/brocard-ramanujan/blob/d7b08e3d5ff536f5f39830d547b6eab9cd64aef4/lean/original/Brocard.lean), remains in Git history; it required one `native_decide` axiom and is not imported by the current development.

## Palomar registration

The [self-contained Lean 4.36.0 package at `0648262`](https://github.com/Tariolle/brocard-ramanujan/tree/064826230832ae3fdbad50cc0b242df1a528839b) was registered on December 18, 2026 as [PALOMAR-2026-12-18-000178, version 1](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-18-000178&version=1).

Palomar verified `Erdos398.erdos_398` with the Lean kernel, `nanoda` and `con-ron`. The theorem depends only on `propext`, `Classical.choice` and `Quot.sound`. The registered package contains the same mathematical argument as the Lean 4.34.1 development on `main`.

## Independent AI-assisted verification

Erdős Problem a Day independently rebuilt the [submitted Lean 4.36.0 package at `0648262`](https://github.com/Tariolle/brocard-ramanujan/tree/064826230832ae3fdbad50cc0b242df1a528839b) in an AI-assisted review. The reviewers checked that the theorem has the same type as the Formal Conjectures statement, ran `leanchecker --fresh Solution`, and rechecked the finite sieve in separately written code. The theorem uses only Lean's three standard axioms. See the [public review](https://erdosproblemaday.com/submission/6bvhda) and [verification bundle](https://github.com/pw/erdosproblemaday-verification/tree/main/398/tariolle-lean-rebuilt). This is separate from Palomar registration and does not constitute human peer review of the upstream spectral inequality.

## Mathematical notes and separate finite checks

These standalone notes and finite checkers are not imported by the Lean proof:

1. [One interval](notes/one-interval/OneInterval.txt): a pen-and-paper derivation using the preprint's two-layer inequality (not a proof of the underlying preprint). The Lean proof above uses a related formal interface. Run `python3 notes/one-interval/verify.py` for an independent rational-constant and finite-sieve check through 999,999.
2. [Spectral pullback](notes/spectral-pullback/SpectralPullback.txt): an alternative source-pinned reduction with a higher cutoff. Its [C++ checker](notes/spectral-pullback/finite.cpp) covers `0 ≤ n < 2²⁷`; reproduction commands are in §4. Both notes specify their mathematical inputs.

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
