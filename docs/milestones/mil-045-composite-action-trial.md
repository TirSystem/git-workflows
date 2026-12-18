# A job's steps can live in their own composite action: a trial with the credential scan

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-045 |
| CrossReference | [BC-001], [US-001], [PP-001], [MIL-021], [MIL-044], [ADR-0019], [RC-198] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-18 | Deprecated | Jens Tirsvad Nielsen | S01 | Initial version; S01 asked in chat on 2026-12-18 to split `ci.yml` and `cd.yml` into underlying YAML files and to plan the trial; Go in RC-198, accepted by S01 in chat | [aee16e0] |
| 2026-12-18 | Accepted | Jens Tirsvad Nielsen | S01 | Evidence and verdict of the trial: No-Go on criterion 3, a moved tag is not picked up (RC-199), accepted by S01 in chat | [53b4f4a] |

---

## Purpose

`ci.yml` of the scoped `CI` ([ADR-0019]) holds about twenty jobs, each with its rules and its steps in
one file. S01 asked on 2026-12-18 whether the files can be split: the scoped file keeps the rules and
dependencies, and a file of its own holds what each job does. This milestone tries that with one job,
`secret-scan`, before anything live changes.

The form tried is a composite action, `actions/<job>/action.yml`: `needs`, `if`, `runs-on`,
`permissions`, `timeout-minutes` and `outputs` stay in the scoped file, and the steps move. A reusable
workflow (`workflow_call`) is not tried: it would move the job itself and may change the status names
that `CD` and the branch protection read.

Questions that are S01's to decide. The author's recommendations:

1. **Scope.** Recommendation: `secret-scan` only. The other jobs and `cd.yml` are a later milestone,
   planned only on a Go.
2. **Where it is tried.** Recommendation: the action on a branch of this repository that is not merged,
   called by a workflow of `TirSystem/ci-readback-scratch`. Nothing on `main` changes.
3. **The moved tag.** A caller would name the major tag `v4`, and the PC runners keep downloaded
   actions (`offline_mode`). Recommendation: move a tag of a small action in the scratch repository,
   never a tag of this repository.
4. **What a failure of criterion 3 means.** Recommendation: No-Go for calling the action by a moving
   tag; the shared scripts keep their checkout step and no job is split until another way is tried.

## Deliverable

- The action `actions/secret-scan/action.yml` on a trial branch.
- The read-back in the scratch repository, and a written verdict in this document with a review.

Not in this milestone: a change to `ci.yml` or `cd.yml`, a merge of the action, a release, or a split
of any other job.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The action scans as the job does | In the scratch repository a made-up credential makes the job red with the finding named by file and line, and a clean commit leaves it green | Another result |
| 2 | The action reaches the shared scripts without a checkout step of their own | The log shows `tools/secret_scan.py` run from the downloaded action | The scripts must be fetched separately |
| 3 | A moved tag is picked up | On a runner with `offline_mode`, a run after the tag moved executes the new commit | The old commit runs |
| 4 | A stuck or red step can still be found | The log shows where the action is and which of its commands failed; what is lost against today is written down | A failing command cannot be told from the log |
| 5 | The status name is unchanged | The status reads `<workflow> / secret-scan (<event>)`, with no extra level | The name gains a level |
| 6 | The verdict is recorded | Go or No-Go for the further split, with what it would cost, reviewed (RC) | No record |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-044] (delivered) | `secret-scan` only scans, so the action has one thing to do |
| `TirSystem/ci-readback-scratch` | The place of the trial |
| The PC runners | They have `offline_mode` on, which criterion 3 is about |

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
| 1 | Write the trial action | `actions/secret-scan/action.yml` on a branch, calling `tools/secret_scan.py` through the action's own path (criteria 2 and 5). | No | |
| 2 | Run it in the scratch repository | A clean and a made-up-credential run; record the log and the status name (criteria 1, 2, 4 and 5). | No | |
| 3 | Try a moved tag | A small action in the scratch repository, called by a tag; move the tag and run again on a PC runner (criterion 3). | No | |
| 4 | Record the verdict | Evidence and Go or No-Go in this document, with its review (criterion 6). | No | |

---

## Evidence and verdict

Read on 2026-12-18. The action is on the branch `trial-secret-scan-action` of this repository, commit
`572b9e4`, not merged; its callers are on the branch `trial-mil045` of
`TirSystem/ci-readback-scratch`.

| Criterion | What the trial showed | Result |
| --- | --- | --- |
| 1 Scans as the job does | Run 13348, a clean commit: green, no finding. Run 13349, a made-up GitHub token: red, one finding named by file and line | Go |
| 2 Reaches the scripts | The log runs `tools/secret_scan.py` through `github.action_path`; no checkout step for the scripts | Go |
| 3 A moved tag is picked up | A small action behind a tag, 24 jobs per run. Before the move, run 13352: the 6 jobs on `tirsystem-runner-pc-light` ran version ONE (`64583bc`). After the tag moved to `6e64341`, runs 13353 and 13354: all 15 jobs on `pc-light` still ran ONE, all 33 jobs on `rootless-runner` and `tirsystem-runner-light` ran TWO | **No-Go** |
| 4 A red step can be found | The failing command heads its log group and the finding is printed. The web view and the API show one step for the whole action, so the status and time of each inner step are lost | Go |
| 5 Status name unchanged | `Trial / secret-scan (push)` | Go |

**Verdict: No-Go for calling a composite action by a moving tag.** A runner with `offline_mode` keeps
the first commit it downloaded for a tag, without a word in the job's result. A fix, also a security
fix, would not reach that runner. As S01 chose, no job is split until another way is tried.

What a further trial could try, none of them tried here:

| Way | Cost |
| --- | --- |
| Call by an exact release tag or a full commit hash | `ci.yml` is edited at every release that changes an action, after the release exists |
| Turn `offline_mode` off on the runners | Each job fetches its actions again, and every runner that serves the organisations must be set so |
| Keep the steps in `ci.yml` and move only long logic into scripts under `tools/` | No new files per job; the scripts are fetched by `actions/checkout` as today |

A caller must also name the action by its full URL, as the runners resolve a short name against
github.com; this is read from the runner's log and was not tried.

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[MIL-044]: ./mil-044-detect-job-in-ci.md
[ADR-0019]: ../adr/adr-0019-ci-and-cd-scoped-workflows.md
[RC-198]: ../sqa/reviews/rc-198-mil-045-pp-001.md
[aee16e0]: https://git.tirsystem.com/TirSystem/git-workflows/commit/aee16e0cd9258ad0db06eb51cbfaa5a9c477d58e
[53b4f4a]: https://git.tirsystem.com/TirSystem/git-workflows/commit/53b4f4a94883ced2bb68b21767d9ea085525cc9d
