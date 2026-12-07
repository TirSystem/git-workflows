# ADR-0026: Rust tests with coverage and a format check as jobs of the scoped CI

## Metadata
| Key | Value |
| --- | --- |
| ID | ADR-0026 |
| CrossReference | [MIL-032], [ADR-0025], [ADR-0024], [ADR-0022], [ADR-0020], [ADR-0019], [ADR-0010], [BC-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-07 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version: decisions 1 to 5 as recommended in [MIL-032] and accepted by S01 in chat on 2026-12-06; the format job added as S01 asked in chat on 2026-12-06 (the same chain as Python); the details made exact by task 1; Go in RC-165 | [02ab431] |

Allowed Status values: `Proposed`, `Accepted`, `Rejected`, `Deprecated`, `Superseded by ADR-NNNN`.

---

## Context

[MIL-032] asks for the tests of every Rust repository to run, with coverage, in the scoped `CI`
([ADR-0019]), in the way [ADR-0020], [ADR-0022] and [ADR-0025] do it for C#, Python, C and C++. A job
of `.gitea/scoped_workflows/ci.yml` runs in every repository of every organisation of the instance, and
its checks are required where a branch rule names the pattern `TirSystem/git-workflows: *`. Objectives
O4 and O5 of [BC-001] trace to it. S01 accepted the recommendations of questions 1 to 5 of the milestone
in chat on 2026-12-06, and asked there for the chain `secret-scan`, format check, tests, coverage for
Python and Rust, as [ADR-0024] made it for Python; the milestone's line that leaves `cargo fmt` out is
therefore changed by this decision (the formatting only; `cargo clippy` stays out).

What task 1 found on 2026-12-07 (the evidence of task 1 in [MIL-032]): of the 145 repositories of the
instance none has a `Cargo.toml` in the root, so no repository is turned red and the read-back uses a
scratch repository. In the runner image `ubuntu-latest` (Ubuntu 26.04, root, `curl`, no Rust) `rustup`
installs the minimal profile with `llvm-tools` and `rustfmt` in about 20 seconds and `cargo-llvm-cov`
compiles in about 30 seconds. `cargo-llvm-cov` 0.8.5 failed with "not found object files" against the
current stable toolchain (1.100.1) and 0.9.4 works, so the version is pinned and moves in a release.

The forces are those of [ADR-0020] and [ADR-0025]: least privilege (a pull request's code never runs
with a token that can write), nothing in other repositories, one script with offline tests (`QC-WF-001`
criterion 20), and the same coverage giving the same bytes.

Options considered:

| Option | Why not chosen |
| --- | --- |
| `curl https://sh.rustup.rs \| sh` | Runs a script that is not checked; the `rustup-init` binary has a published SHA-256 that the job checks, as it does for `uv` |
| `cargo tarpaulin` or `grcov` | `cargo-llvm-cov` uses the compiler's own instrumentation and writes Cobertura itself |
| The system toolchain of the image | The image has none |
| A matrix of toolchains | Out of scope; one toolchain per repository |
| `cargo clippy` in the chain | A lint milestone of its own if S01 wants one |
| A major release | Not needed: no repository turns red |

## Decision

The scoped `CI` checks the formatting of every Cargo project in a read-only job `rust-format`, tests it
in a read-only job `rust-tests` that waits for it, and on a push to `main` a job `rust-coverage` commits
the coverage to the folder `rust/` of the branch `coverage`; in any other repository all three are
skipped. The chain is `secret-scan`, `rust-format`, `rust-tests`, `rust-coverage`. The script is
`tools/rust_tests_job.py`, which publishes through `tools/coverage_branch.py`.

**Detection.** Two more steps of `secret-scan`, after the C and C++ step:
`python3 shared-scripts/tools/rust_tests_job.py detect` writes the job output `rust`, and `detect-format`
writes `rust_format`. They ignore everything under `framework/` and `shared-scripts/`. `rust` is `true`
when the root has a tracked `Cargo.toml` (a package or a workspace) and no `.rust-tests-off`.
`rust_format` is `true` where `rust` is, unless the root has `.rust-format-off`. A file's first line is
printed as the reason. The steps never fail the scan.

**The job `rust-format`** needs `secret-scan`, runs when `needs.secret-scan.outputs.rust_format ==
'true'`, on a pull request and on a push to `main`, with `contents: read` and a timeout of 10 minutes.
It installs the toolchain (below) and runs `cargo fmt --all --check` by the repository's own
`rustfmt.toml`; it is red when a file would change.

**The job `rust-tests`** needs `secret-scan` and `rust-format`, runs when `secret-scan` succeeded,
`rust` is `true` and `rust-format` succeeded or was skipped (the condition of [ADR-0024]), with
`contents: read` and a timeout of 30 minutes. It runs `rust_tests_job.py run`, which:

1. Installs `rustup` from `static.rust-lang.org` at a pinned version (1.29.3) after checking its
   SHA-256, into the runner's temporary folder (`RUSTUP_HOME` and `CARGO_HOME` there), with no default
   toolchain.
2. Chooses the toolchain: the `channel` of `rust-toolchain.toml`, or the first word of `rust-toolchain`,
   when the repository has one; otherwise the pinned stable version 1.100.1. It installs it with the
   minimal profile and the components `llvm-tools` and `rustfmt`, and selects it with `RUSTUP_TOOLCHAIN`.
3. Installs `cargo-llvm-cov` 0.9.4 with `cargo install --locked`.
4. Runs `cargo llvm-cov --workspace --cobertura` with `--locked` when `Cargo.lock` is tracked, leaving
   out the folders `tests`, `benches` and `examples` from the report; that runs `cargo test`. A failed
   build or test is red, and the log names the failing tests (the test harness's own summary). The
   repository's own folder `target` is used and is not committed.
5. Prints the line coverage (lines covered of lines valid, rounded as `tools/badges.py` rounds), with no
   minimum, and writes `coverage.xml` (normalised by the shared module: the timestamp set to `0` and the
   packages in order of name; the source path made relative), `coverage.md` and `coverage.svg`.
6. On a push to `main` only, keeps the three files as the run artifact `rust-coverage`.

A project with no test is not red: it reports 0 lines covered of its lines.

**The job `rust-coverage`** needs `rust-tests`, runs only on a push to `main` when `rust-tests`
succeeded, with `contents: write`. It runs none of the repository's code: it downloads the artifact and
runs `rust_tests_job.py publish`, which commits the three files to the folder `rust/` of the branch
`coverage` as `rust-coverage <rust-coverage@invalid>` through the shared module, with the behaviour of
[ADR-0022].

**Statuses.** `CI / rust-format`, `CI / rust-tests` and `CI / rust-coverage`, each with the event in
brackets; all `skipped` in a repository that is not a Cargo project (and `rust-format` also with
`.rust-format-off` or `.rust-tests-off`); `rust-coverage` `skipped` on a pull request. `CD` does not wait
for them.

**Release.** The script is released first (a minor version), because the jobs fetch it at `v4`; the jobs
follow in the next minor version.

## Consequences

**Positive:**

- A Rust repository with tests is format-checked, tested and measured on each pull request with no
  workflow of its own; a red check blocks the merge through the existing pattern.
- A repository with several languages keeps every result on one branch, in its own folder.
- A pull request's code never runs with a token that can write.

**Negative:**

- The toolchain and the packages are downloaded on every run (about a minute before the build); an
  outage of `static.rust-lang.org`, GitHub or crates.io makes the check red. The versions of `rustup`,
  the default toolchain and `cargo-llvm-cov` are pinned and moved by hand.
- Inline tests of a source file count in the coverage, as `cargo-llvm-cov` counts them.
- A project whose tests need a display, a service or a library the image lacks opts out.

**Security:** the trust boundary is the token of the run, as in [ADR-0020]. A pull request's code (its
build scripts, procedural macros and tests) runs with `contents: read`; `contents: write` is given only
to `rust-coverage`, on a push to `main`, which runs no code of the repository and writes only the branch
`coverage`. `rustup` is checked against its published SHA-256. This project has no Security Baseline or
Threat Model yet, so no control or entry is named.

## Affected Artifacts

- [MIL-032] — the milestone this decision belongs to; its scope now includes `cargo fmt` (S01, chat of
  2026-12-06); tasks 3 to 6 build what is decided here.
- [ADR-0025] — the shared helpers and the branch `coverage` folders are reused; unchanged.
- [ADR-0024] — the chain and the opt-out rules are the same for Rust; unchanged.
- [ADR-0019] — `ci.yml` gets three jobs and two steps in `secret-scan`.
- [ADR-0010] — the badge format and `tools/badges.py` are reused.
- [BC-001] — objectives O4 and O5.

---

[MIL-032]: ../milestones/mil-032-rust-tests-in-ci.md
[ADR-0025]: ./adr-0025-cpp-tests-in-ci.md
[ADR-0024]: ./adr-0024-python-format-in-ci.md
[ADR-0022]: ./adr-0022-python-tests-in-ci.md
[ADR-0020]: ./adr-0020-csharp-tests-in-ci.md
[ADR-0019]: ./adr-0019-ci-and-cd-scoped-workflows.md
[ADR-0010]: ./adr-0010-code-metrics-badges-contract.md
[BC-001]: ../business-case.md
[02ab431]: https://git.tirsystem.com/TirSystem/git-workflows/commit/02ab43137e3b82d212c38a6f92661096018d3207
