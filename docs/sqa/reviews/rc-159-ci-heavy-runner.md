# Review Record: the C# jobs of the scoped CI on the heavy runner

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-159 |
| CrossReference | [MIL-030], [ADR-0020], [ADR-0021], [QC-WF-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-06 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version; verdict Go in autonomous mode, the pull request merged by the AI when its checks are green; open to challenge by S01 in the run summary | [23c7839] |

---

## Artifact Under Review

- Instance reviewed: task 8 of [MIL-030]: the `runs-on` of the jobs `csharp-tests` and `csharp-format` in `.gitea/scoped_workflows/ci.yml`, the README requirement, the wiki pages `Home`, `Home-da` and `Home-ms`, the changelog entry and the tests of `tests/test_validate_repo.py`
- Checklist used: [QC-WF-001]
- Scope: delta review of the two jobs, reason: S01 asked in chat on 2026-12-06 that at least `csharp-tests` run on the runner `ubuntu-heavy` (3 CPUs, 2 GB, one job), the light runner having 1 CPU and 1.5 GB
- Language and domain: n/a (workflow and tests; the Danish and Bahasa Malaysia sentence of the wiki has no native reader)
- Language reviewer: none
- Mode: autonomous, not independent (the AI reviewed the change as stand-in for S01)
- Review date: 2026-12-06

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| WF 5 | Job names have no space | Pass | Unchanged. |
| WF 14 | Every job has `runs-on` and a timeout | Pass | `ubuntu-heavy` with the timeouts it had (30 and 15 minutes). |
| Permissions | Least privilege | Pass | Unchanged: `contents: read`. |
| Behaviour | Only the runner label changes | Pass | The diff changes two `runs-on` values and adds comments; no step changes. |
| Tests | The label is pinned | Pass | The two job tests assert `ubuntu-heavy`; a new test asserts that exactly these two jobs use it and every other job uses `ubuntu-latest`. The wiki check and the full suite pass. |

The runner list of the instance (the admin API, 2026-12-06) shows `tirsystem-runner-heavy` online with the label `ubuntu-heavy` and `tirsystem-runner-light` with `ubuntu-light`, `ubuntu-latest`, `ubuntu-24.04` and `ubuntu-22.04`. Nothing is assumed about the image of the heavy runner: the first C# run after the merge is read back.

## Overall Verdict

Go. No reviewed criterion fails. The review is not independent. A job with the label `ubuntu-heavy` waits while the one heavy runner is busy, so C# runs queue behind each other; a second runner with the same label (S01's PC) lets the instance take either.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Register the PC as a second `ubuntu-heavy` runner, if wanted | S01 | 2026-12-08 |

---

[MIL-030]: ../../milestones/mil-030-python-tests-in-ci.md
[ADR-0020]: ../../adr/adr-0020-csharp-tests-in-ci.md
[ADR-0021]: ../../adr/adr-0021-csharp-format-in-ci.md
[QC-WF-001]: ../../../framework/qc/code/qc-workflow.md
[23c7839]: https://git.tirsystem.com/TirSystem/git-workflows/commit/23c7839a4ec2c12df6720ed40e209f2568c8a7df
