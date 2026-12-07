# Review Record: the C and C++ jobs and their read-back (MIL-031 tasks 3 to 6)

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-164 |
| CrossReference | [MIL-031], [ADR-0025], [PP-001], [QC-WF-001], [QC-MIL-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-07 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version; verdict Go in autonomous mode: the script, the jobs, their documents and the read-back of tasks 3 to 6 | [a9bcd9f] |

---

## Artifact Under Review

- Instance reviewed: [MIL-031] tasks 3 to 6: `tools/cpp_tests_job.py`, the shared helpers of `tools/coverage_branch.py`, the step `cpp` of `secret-scan` and the jobs `cpp-tests` and `cpp-coverage` in `.gitea/scoped_workflows/ci.yml`, the README, `guides/adoption-rules.md`, the six wiki pages, the changelog, the tests, and the Evidence of task 6 of [MIL-031]
- Checklist used: [QC-WF-001]; [QC-MIL-001] for the milestone
- Scope: delta review of `ci.yml` (a step and two jobs added) and of [MIL-031] (criteria 3 to 8)
- Language and domain: n/a (workflow and milestone are English; the wiki pages in Danish and Bahasa Malaysia were written by the agent and read by the AI, with no native reviewer)
- Language reviewer: none
- Mode: autonomous, not independent (the agent wrote the change; the AI reviewed it as stand-in for S01)
- Review date: 2026-12-07

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| WF 5 | Job names have no space | Pass | `cpp-tests`, `cpp-coverage`. |
| WF 20 | The logic is a file, not a long `run:` block | Pass | Each step runs one command of `tools/cpp_tests_job.py`. |
| Permissions | Least privilege | Pass | `cpp-tests` has `contents: read`; `cpp-coverage` has `contents: write`, runs only on a push to `main` and runs no code of the repository; pinned by tests. |
| Pinning | Actions pinned to exact versions | Pass | `actions/checkout@v4.2.2`, `upload-artifact@v3.2.1`, `download-artifact@v3.1.0`; `cmake` 4.5.1 and `gcovr` 8.9 are pinned in the script. |
| MIL 3 | In a repository that is not a CMake project with tests the jobs install nothing | Pass | The jobs are `skipped` in `TirSystem/git-workflows` itself (pull request and push of the release PR); 10 offline tests of the detection, including `.cpp-tests-off`, a `Makefile`, a `meson.build` and a commented call. |
| MIL 4 | A failed test is red and named; passing tests give the coverage in the log | Pass | Scratch repository `TirSystem/ci-readback-scratch`: the red pull request log has `1 - calc (Failed)` and `::error::[cpp-tests] a test failed`; the green one has `::notice::[cpp-tests] line coverage: 1 of 2 lines (50%)`. |
| MIL 5 | The folder `cpp/` of the branch `coverage` after two pushes; a pull request writes nothing | Pass | After the first push to `main` the branch has `cpp/coverage.xml`, `.md` and `.svg` and keeps `python/`; a second push with the same coverage left the head `62ebf39` unchanged; `cpp-coverage` is `skipped` on every pull request; no token appears in the logs read. |
| MIL 6 | Every earlier job keeps its name, order and behaviour | Pass | The existing tests of `ci.yml` pass unchanged; the full suite of 1653 tests is green. |
| MIL 7 | Documents describe the jobs | Pass | `build_wiki.py --check` and `changelog.py check` are clean; the Danish and Bahasa Malaysia rows of the CI table also gained the missing `python-format`. |
| MIL 8 | Two releases and the jobs seen working | Pass | 4.13.0 (script, tag `v4.13.0` = `v4`) then 4.14.0 (jobs, tag `v4.14.0` = `v4`); the jobs ran in one CMake repository and were skipped in one that is not. |

Full suite: passed.

## Overall Verdict

Go. No reviewed criterion fails. The review is not independent. Stand-in note: the Danish and Bahasa
Malaysia text has no native reader. A repository with its own compiler needs, a display or a
library the runner image lacks opts out with `.cpp-tests-off`; no repository of the instance needed
it on 2026-12-07.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Read the Danish and Bahasa Malaysia wiki text of the C and C++ tests | S01 | 2026-12-22 |

---

[MIL-031]: ../../milestones/mil-031-cpp-tests-in-ci.md
[ADR-0025]: ../../adr/adr-0025-cpp-tests-in-ci.md
[PP-001]: ../../project-plan.md
[QC-WF-001]: ../../../framework/qc/code/qc-workflow.md
[QC-MIL-001]: ../../../framework/qc/artifacts/qc-milestones-gateways.md
[a9bcd9f]: https://git.tirsystem.com/TirSystem/git-workflows/commit/a9bcd9f400a495b64c8f3bcd975e337d43984a9d
