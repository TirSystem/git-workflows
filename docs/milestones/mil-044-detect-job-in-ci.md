# The scan job only scans: language detection is its own job

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-044 |
| CrossReference | [BC-001], [US-001], [PP-001], [MIL-021], [MIL-037], [ADR-0019], [RC-193] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-18 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version; S01 asked for the split and accepted the plan with the five recommended choices in chat on 2026-12-18; Go in RC-193 | [1f04458] |

---

## Purpose

Decide how the scoped `CI` separates the credential scan from the detection of the languages of a
repository. Today the job `secret-scan` ([ADR-0019]) also runs the `detect` steps of the C#, Python,
C++ and Rust jobs and publishes their outputs, so the required check `CI / secret-scan` is named for one
thing and does three: it scans, it decides which language jobs run, and it is the gate the others wait
on. S01 asked on 2026-12-18 for the split.

Questions that are S01's to decide. The author's recommendations:

1. **One new job.** Recommendation: a job `detect`, which needs `secret-scan` and publishes the outputs
   that `secret-scan` publishes today. A red scan still skips it and everything after it. `validate`,
   `opengrep`, `release-check`, `english-comments` and `framework-checks` keep `needs: secret-scan` and
   run beside `detect`.
2. **Who reads the outputs.** Recommendation: every language job needs `detect` and reads its outputs
   from it. Their `always()` conditions test `needs.detect.result == 'success'` in place of the result of
   `secret-scan`.
3. **What `CD` waits for.** `detect` reports a status on every push, so `CD` would otherwise release
   from a commit whose `detect` is red. Recommendation: `CI / detect` joins the statuses `wait-for-ci`
   reads (`CI_JOBS` of `tools/cd_pipeline.py`).
4. **Required checks.** Recommendation: no migration. The pattern `TirSystem/git-workflows: *` already
   covers `CI / detect (pull_request)`, and `CI / secret-scan` keeps its name and meaning.
5. **Release type.** Recommendation: a minor release. No name or meaning of an existing check changes;
   a new status is added.

## Deliverable

- The decisions, recorded as an amendment of [ADR-0019].
- `ci.yml` with the job `detect`, the trimmed `secret-scan` and the rewired language jobs; `cd.yml` and
  `tools/cd_pipeline.py` waiting for `CI / detect`; the comments of the detect scripts naming `detect`.
- Offline tests of the workflow shape and of the wait.
- The README, `guides/adoption-rules.md`, `guides/repository-settings.md`, the wiki pages in three
  languages and the changelog entry.
- One release.

Not in this milestone: a rename of any existing job or status, the runner labels (done in [MIL-037]),
new languages, and a change to which repositories each language job runs in.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The decisions are recorded and reviewed before the workflow changes | The amendment has a `Go` review (RC) | The workflow comes first |
| 2 | `secret-scan` only scans | Offline test: its steps are the checkouts and the two `secret_scan.py` commands, and it has no outputs | A detect step or an output stays in it |
| 3 | The language jobs run exactly where they ran | Offline tests: each language job needs `detect`, reads only `needs.detect.outputs`, and the `always()` jobs test `needs.detect.result` | A language job reads `secret-scan` outputs, or runs where it did not |
| 4 | A red scan skips everything after it | Read-back in the scratch repository: a commit with a test credential leaves `detect` and every language job `skipped` | A job after a red scan runs |
| 5 | `CD` waits for `detect` | `tests/test_cd_workflow.py` finds `CI_JOBS` equal to the jobs that report on every push, and a red `detect` stops `wait-for-ci` | `CD` releases from a commit whose `detect` is red |
| 6 | Released and read back | The read-back run of C#, Python, C++ and Rust scratch repositories shows the same jobs as before the release, with `CI / detect` green, and the extra runner start is timed | A repository runs a different set of jobs |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-021], [MIL-037] (delivered) | The scoped workflows and their runner labels, which the job `detect` uses |
| The runner `ubuntu-light` | One more job start per run; the job reads files only |
| S01 | Decides the five questions and when the release is made |

## Traceability

| Business Case objective / KPI / user story | Reference |
| --- | --- |
| O4 (shared quality-check workflows) | [BC-001] |
| User stories | [US-001] (no new story: the tasks are technical) |

## Ownership

| Role | Stakeholder ID (SA) |
| --- | --- |
| Owner | S05 |
| Approving reviewer | S01 |

## Target Date

2026-12-24, proposed by the author: inside the plan window, whose last decision is 2026-12-26
([PP-001]).

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Record the decision | Write and review the amendment of [ADR-0019] (criterion 1). | No | |
| 2 | Split the job | `ci.yml`: add `detect`, trim `secret-scan`, rewire the language jobs; the scripts name `detect` in their comments; offline tests (criteria 2 and 3). | No | |
| 3 | Make `CD` wait for it | `cd.yml` comment, `CI_JOBS` in `tools/cd_pipeline.py` and the tests of the wait (criterion 5). | No | |
| 4 | Describe it | README, adoption rules, repository settings guide, wiki pages in three languages and the changelog entry. | No | |
| 5 | Release and read it back | Release, then read the jobs back in a red-scan commit and in a C#, Python, C++ and Rust scratch repository (criteria 4 and 6). | No | |

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[MIL-037]: ./mil-037-ci-runner-labels.md
[ADR-0019]: ../adr/adr-0019-ci-and-cd-scoped-workflows.md
[RC-193]: ../sqa/reviews/rc-193-mil-044-pp-001.md
[1f04458]: https://git.tirsystem.com/TirSystem/git-workflows/commit/1f04458620a0bf58710442be04bf9e78b6245c63
