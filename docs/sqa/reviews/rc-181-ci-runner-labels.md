# Review Record: the runner labels of the jobs of the scoped CI

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-181 |
| CrossReference | [MIL-037], [ADR-0020], [RC-159], [QC-WF-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-10 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version; verdict Go in autonomous mode; the edit of `ci.yml` is S01's own, the review is not independent | [bb99ac7] |

---

## Artifact Under Review

- Instance reviewed: the `runs-on` of every job in `.gitea/scoped_workflows/ci.yml` (S01's edit of 2026-12-09), the README requirement, the wiki pages `Home`, `Home-da` and `Home-ms`, the changelog entry 4.18.0 (task 1 of [MIL-037]) and the tests of `tests/test_validate_repo.py` and `tests/test_release.py` that pin the labels
- Checklist used: [QC-WF-001]
- Scope: delta review of the labels, reason: S01 changed the 17 jobs from `ubuntu-latest` to `ubuntu-light` (11) or `ubuntu-heavy` (6) and asked for a pull request
- Language and domain: n/a (workflow and tests; the Danish and Bahasa Malaysia sentences of the wiki have no native reader)
- Language reviewer: none
- Mode: autonomous, not independent (S01 wrote the edit; the AI reviewed it as stand-in for S01 and wrote the text around it)
- Review date: 2026-12-10

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| WF 5 | Job names have no space | Pass | Unchanged. |
| WF 14 | Every job has `runs-on` and a timeout | Pass | 17 jobs: 11 `ubuntu-light`, 6 `ubuntu-heavy` (`csharp-tests`, `csharp-format`, `csharp-supply-chain`, `python-tests`, `cpp-tests`, `rust-tests`); the timeouts are unchanged. |
| Permissions | Least privilege | Pass | Unchanged: no `permissions` block is touched. |
| Behaviour | Only the runner label changes | Pass | The diff is 17 `runs-on` lines; no step changes. |
| Release | The entry covers what the tag releases | Pass | 4.18.0 also holds the Added entry of MIL-038 (pull request 590), which was merged under Unreleased and is released by the same tag. |
| Tests | The labels are pinned | Pass | The test that pinned three heavy jobs and `ubuntu-latest` for the rest now pins the six heavy jobs and `ubuntu-light` for the rest; the full suite passes. |

The runner list of the instance (the admin API, 2026-12-10): online `tirsystem-runner-light` with `ubuntu-light`, `ubuntu-latest`, `ubuntu-24.04` and `ubuntu-22.04`; online `tirsystem-runner-heavy` with `ubuntu-heavy`; online `rootless-runner` with `ubuntu-latest`, `ubuntu-24.04` and `ubuntu-22.04` and without `ubuntu-light`; offline `tirsystem-runner-pc-light` and `tirsystem-runner-pc-heavy`. Both labels have one online runner (criterion 2 of [MIL-037]).

## Findings

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| F1 | `rootless-runner`, which ran most of the light jobs on 2026-12-09, has no `ubuntu-light` label, so after the merge the 11 light jobs wait for `tirsystem-runner-light`, and for the PC light runner when it is online (it was offline on 2026-12-10). | Medium | Stated in the changelog entry; S01 may give `rootless-runner` the label `ubuntu-light` or accept the queue |
| F2 | The PC light runner, which fails some jobs on its connection to the instance, takes a share of the light jobs. | Info | Known; the settings of the runner are changed on the PC, not here |

## Overall Verdict

Go. No reviewed criterion fails; F1 is a consequence the author of the edit may already have meant, and is named so it is not a surprise. The review is not independent.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Decide whether `rootless-runner` gets the label `ubuntu-light` (F1) | S01 | 2026-12-11 |

---

[MIL-037]: ../../milestones/mil-037-ci-runner-labels.md
[ADR-0020]: ../../adr/adr-0020-csharp-tests-in-ci.md
[RC-159]: ./rc-159-ci-heavy-runner.md
[QC-WF-001]: ../../../framework/qc/code/qc-workflow.md
[bb99ac7]: https://git.tirsystem.com/TirSystem/git-workflows/commit/bb99ac71556e982966a0b234118e312cfb96d928
