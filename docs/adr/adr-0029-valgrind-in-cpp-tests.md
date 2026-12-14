# C and C++ tests are run under Valgrind in the job cpp-tests

## Metadata
| Key | Value |
| --- | --- |
| ID | ADR-0029 |
| CrossReference | [MIL-043], [ADR-0025], [ADR-0019], [BC-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-14 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version: the five choices of [MIL-043], accepted by S01 in chat on 2026-12-14, with the mechanism proven in the runner image; Go in RC-190 | [4d6ce13] |

Allowed Status values: `Proposed`, `Accepted`, `Rejected`, `Deprecated`, `Superseded by ADR-NNNN`.

---

## Context

S01 asked on 2026-12-14 that C and C++ are checked for memory leaks with Valgrind, also in the scoped
`CI`. The job `cpp-tests` ([ADR-0025]) builds a CMake project and runs its tests, but looks for no
leak. The runner images have no `valgrind`, the job runs as root, and `ci.yml` is read live from
`main` while the job script comes from the tag `v4` ([ADR-0019]).

On 2026-12-14 a probe ran in `docker.gitea.com/runner-images:ubuntu-24.04` with Valgrind 3.22.0: a
CMake project whose test leaks failed and was named, and the same project without the leak passed,
when Valgrind started the CTest binary of the `cmake` wheel with `--trace-children=yes`.

Options considered:

| Option | Why not chosen |
| --- | --- |
| A new step or job in `ci.yml` | It would call a script command that no release holds until `v4` moves, and a second job would build the project again |
| `ctest -T memcheck` | A project that only calls `enable_testing()` has no memory-check configuration, and the result of CTest does not report the findings |
| Valgrind on the `ctest` of the virtual environment | It is a Python script, so Valgrind would also judge the Python interpreter |
| Only the exit code of CTest | A test with `PASS_REGULAR_EXPRESSION`, or a shell that drops the exit code of its program, would hide a finding |
| AddressSanitizer on Linux instead | S01 asked for Valgrind; a sanitizer build is a second build and can clash with the flags of the project |

## Decision

1. The command `run` of `tools/cpp_tests_job.py` checks the tests with Valgrind after the tests passed
   and the coverage report is written, on the same build. `ci.yml` does not change.
2. It installs `valgrind` with `apt-get`, when the runner has none, at the version of the
   distribution of the image.
3. Valgrind starts the CTest binary of the `cmake` wheel with `--trace-children=yes`,
   `--leak-check=full`, `--errors-for-leak-kinds=definite,indirect,possible`, `--error-exitcode=1`
   and one log file per process.
4. The job is red when CTest fails under Valgrind, or when any log reports an error: memory definitely,
   indirectly or possibly lost, or another error of Memcheck. The logs with errors are printed.
5. A tracked `valgrind.supp` at the root is passed as suppressions. A file `.cpp-valgrind-off` at the
   root leaves out Valgrind only; its first line is the reason and is printed.
6. The release is a minor version only if no repository of the instance would turn red.

## Consequences

**Positive:**

- A leak in a tested C or C++ program blocks the merge, with no workflow of its own.
- No wiring between `ci.yml` and a release: the check starts when a release moves `v4`.

**Negative:**

- The tests run twice, the second time far slower, inside the job's 30 minutes.
- The install needs the package archive of the distribution; an outage makes the check red, and the
  version of Valgrind follows the image.
- A test that starts a shell or an interpreter has that program checked too; its findings need a
  suppression or the opt-out file.
- A test with a time limit can fail only because Valgrind is slow.
- A repository that enables AddressSanitizer in its own `CMakeLists.txt` cannot run under Valgrind
  and opts out.
- Only code that a test runs is checked, and nothing that builds only for Windows.

**Security:** the job keeps `contents: read` and runs no new code of another source than the
distribution's package archive, whose packages `apt-get` verifies by signature.

## Affected Artifacts

- [MIL-043] — the milestone this decision belongs to.
- [ADR-0025] — extended: `cpp-tests` gets one more check; its other decisions stand.
- [ADR-0019] — unchanged: `ci.yml` is not touched.
- [BC-001] — objective O4.

---

[MIL-043]: ../milestones/mil-043-valgrind-in-cpp-tests.md
[ADR-0025]: ./adr-0025-cpp-tests-in-ci.md
[ADR-0019]: ./adr-0019-ci-and-cd-scoped-workflows.md
[BC-001]: ../business-case.md
[4d6ce13]: https://git.tirsystem.com/TirSystem/git-workflows/commit/4d6ce13e96dca9c4e2752ad4f480dee159213547
