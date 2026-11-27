# MIL-023: A repository description fits the search engine limit on Gitea and GitHub

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-023 |
| CrossReference | [BC-001], [US-001], [MIL-002], [MIL-021], [RC-118], [RC-122], [RC-124] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-11-27 | Deprecated | Jens Tirsvad Nielsen | AI as stand-in for S01 | Task 8 and criterion 10: a CD started by hand fails on a commit with no status; fixed in a patch release (RC-122); the user accepted the addition in chat on 2026-11-27 | [37bde07] |
| 2026-11-27 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Recorded the answer of task 5 and the evidence of criteria 5, 7, 9 and 10 (RC-124) | [2cd6c7a] |

---

## Purpose

Decide that a repository whose description would give a meta description outside 25 to 160
characters is reported, and that a corrected description is known to reach the GitHub mirror.
Bing flags such pages. Issue 380 records the cause: Gitea serves `{name} - {description}` and a
GitHub releases page serves `{description} - Releases · {owner}/{repo}`. The 11 offending
descriptions on `git.tirsystem.com` were corrected by hand on 2026-11-26, but no check stops a new
repository from breaking the limit, and `tools/sync_github_metadata.py` copies the text unchecked.

## Deliverable

The length rule in `guides/repository-settings.md` and `guides/onboarding.md`: a description is at
least 21 characters and at most the smaller of `157 - len(name)` and `146 - len(owner/name)`.
`tools/sync_github_metadata.py` reports a description outside that range in the job `sync-metadata`
with the allowed range, with offline tests. A verified answer to how a description edit reaches the
GitHub mirror, written in the guides. The user story, the wiki pages in three languages, the
adoption rule, the changelog entry and a minor release. A fix, released as a patch, so that a start
by hand of `CD` also works on a commit that has no status (task 8, added 2026-11-27).

Not in this milestone: requiring and validating a description before a repository is created
(that belongs to `TirSystem/repo-foundry`), correcting the descriptions that are still too long
(host changes by their owner), and an override of the Gitea page template on the instance.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | Both guides state the rule: `guides/repository-settings.md` has a `description` row in its repository settings and `guides/onboarding.md` states it where it asks for a description | Both give the minimum 21 and both maximum formulas | A guide has no rule or another one |
| 2 | The check reports an empty, a too short and a too long description with its length and the allowed range of that repository, and is silent inside the range | Tests pass at 20 and 21 characters and at the maximum and one above it, for a case where the Gitea limit is the smaller and one where the GitHub limit is | A boundary is off, or the report gives no range |
| 3 | The check runs for a repository with and without a GitHub push mirror; the GitHub limit uses the owner and name of the mirror when there is one, else those of the Gitea repository | Tests pass for both | A repository without a mirror is not checked |
| 4 | The report is a warning: the run stays green, description and topics are copied as before, and no token is printed | Tests pass | A run turns red or a value is not copied because of the length |
| 5 | A new repository without a valid description is reported on the host after the release | The log of the `sync-metadata` job of a new or scratch repository is read back and shows the warning | No warning in the log |
| 6 | It is established from the host whether the daily schedule starts the scoped `CD` | The answer and its evidence are written in this milestone | It stays assumed |
| 7 | A description edited on Gitea is on the GitHub mirror after the documented step | Gitea and GitHub are read back and are equal, and the guides name the step | GitHub keeps the old text, or the step is not written |
| 8 | The guides, the README, `guides/adoption-rules.md`, the wiki pages in three languages and the changelog describe the check, and none claims a trigger that does not work | The offline tests pass, `python tools/build_wiki.py --check` is clean and `CI` is green | A document contradicts criterion 6, or a check fails |
| 9 | The change is released as a minor version, made by merging the changelog | The tag, the release page and the major tag `v4` are read back through the API | A release made by hand, or `v4` not moved |
| 10 | A `CD` started by hand on a repository whose tip commit has no status reaches `sync-metadata`, and the release script reads such a commit as not validated | Tests pass for the `null` list of both scripts, and after the patch release the log of a manual run on such a repository is read back with a green `wait-for-ci` | A script stops with a traceback, or the description is not copied |

## Dependencies

| Depends on | Reason |
| --- | --- |
| Release 4.0.0 of [MIL-021] (delivered 2026-11-22), not its gate decision | The check runs in the job `sync-metadata` of `cd.yml`, which fetches its script at `v4`; it reaches the other repositories only when `v4` moves |
| [MIL-002] | The onboarding guide that gets the rule |
| S01 | Edits a description, starts `CD` by hand and creates the scratch repository, or gives the go-ahead for each; these are changes on the host |

## Traceability

| Business Case objective / KPI / user story | Reference |
| --- | --- |
| O1 (the metadata sync stays correct, tested and documented) | [BC-001] |
| O3 (diagnosis documented: the report says what is wrong and what is allowed) | [BC-001] |
| The mirror shows the Gitea metadata (US-001.01); a story for the report is added by task 1 | [US-001] |

## Ownership

| Role | Stakeholder ID (SA) |
| --- | --- |
| Owner | S05 |
| Approving reviewer | S01 |

## Target Date

2026-12-04 — proposed by the author, one week from 2026-11-30; the Business Case sets no deadline
and the date is inside the plan window; accepted by S01 in chat on 2026-11-26.

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Write the user story for the description length report | US-001.27 in `docs/user-stories.md`: a DevOps professional is told which repository description is outside the range and what the range is, with its review record. | No | [US-001] |
| 2 | State the description length rule in the guides | Add a `description` row to section 1 of `guides/repository-settings.md` and the rule to step 5 of `guides/onboarding.md`: at least 21 characters, at most the smaller of `157 - len(name)` and `146 - len(owner/name)`, with why (the text each host adds). Say that a new host needs its added text measured first. | No | |
| 3 | Check the description length in the metadata sync | In `tools/sync_github_metadata.py`, report a description outside the range as a `::warning::` with its length and the allowed range, also when the run ends because there is no GitHub mirror or several; where there is one mirror, take its owner and name for the GitHub limit; then copy as before. Keep what each host adds to the text as one named table, so another host is one entry. Offline tests of criteria 2 to 4. The check is not put in `CI`: a description is not part of a change, so it must not block a pull request. | No | |
| 4 | Find out whether the daily schedule starts the scoped CD | Of 1,055 runs read on 2026-11-26 in `git-workflows` (726), `sqa-and-qc` (213), `sqa-qc-checklists` (110) and `prime-numbers-c` (6) none is a scheduled one, and the API returns none for the event `schedule`. Look at the instance after 03:17 and at its log, record the answer here; if the schedule does not run, S01 decides whether documenting the manual start is enough or a scheduled job of this repository is planned as new work. | No | |
| 5 | Confirm a description edit reaches the GitHub mirror | After an edit on Gitea (the corrections of 2026-11-26 can serve), start `CD` by hand and read the description back on both hosts; record whether a push, the schedule and the manual start each copy it, and that a red `CI` of the tip commit stops the copy. A manual start runs every job of `CD`; the milestone sync stays a dry run. | No | [US-001] |
| 6 | Describe the check and how an edit reaches GitHub | README, `guides/onboarding.md`, `guides/troubleshooting.md`, the `CD` row of `guides/adoption-rules.md`, the wiki pages in three languages and an Added entry in `CHANGELOG.md`: editing a description starts nothing, so name the step that copies it, and correct any claim about the daily schedule that task 4 disproves. | No | |
| 7 | Release the description check as a minor version | Merge the changelog entry, read the tag, the page and the major tag `v4` back, then try a new repository without a valid description and read the warning from its `CD` log (criteria 5 and 9). | No | |
| 8 | Read a commit without statuses in the CD scripts | Gitea answers `"statuses": null` for a commit that has none, and `tools/cd_pipeline.py` and `tools/release.py` stop with a `TypeError` (run 11126 of `iac-node-forge-winui3`). Read it as an empty list, with a test for each script, release as a patch and start `CD` by hand on that repository again (criteria 7 and 10). | No | [US-001] |

## Answer of task 4: the daily schedule does not start the scoped CD

Read on 2026-11-27 after 05:00 UTC, so after that day's 03:17 UTC, on Gitea 28.3.0.

| Evidence | Result |
| --- | --- |
| [Gitea documentation of scoped workflows](https://docs.gitea.com/usage/actions/scoped-workflows), section "Limitations" (28.x documentation, not the page of 28.3.0 itself) | "`on: schedule` and `on: workflow_run` are currently not supported as scoped workflow triggers." |
| The runs of the 140 repositories the token sees, 8,201 in all | 18 were started by a schedule, none of them of a scoped workflow |
| Those 18 | `.gitea/workflows/sync-github-metadata.yml`, a workflow of the repository itself, in `Tirsvad-Udemy-100-days-of-code/001-band-name-generator`, daily from 2026-10-28 to 2026-11-14 (the folder is gone now) |

So the instance runs schedules, but not one declared in a scoped workflow: the `schedule` of
`cd.yml` does nothing. The log of the host was not read.

Decided by S01 in chat on 2026-11-27: document the manual start only; no scheduled job is
planned. The trigger stays declared in `cd.yml`, where a comment says it never starts a run.
Anything left to it, such as publishing an accepted milestone that no push published, needs a
manual start. The README, the guides, the wiki, the comments of `cd.yml` and
`tools/cd_pipeline.py`, ADR-0019, [US-001] and UC-001 say so.

## Answer of task 5: how an edit on Gitea reaches the GitHub mirror

Read on 2026-11-27.

| Trigger | Copies the edit | Evidence |
| --- | --- | --- |
| A push to `main` | Yes | Run 11118 of `git-workflows`: `sync-metadata` logs `Synced description and topics to TirSystem/git-workflows.` |
| A manual start of `CD` | Yes, from release 4.1.1 | Run 11135 of `iac-node-forge-winui3`; see below |
| The daily schedule | No | The answer of task 4 |
| A red `CI` of the tip commit | Stops the copy | Run 11122 of `scratch-ci-probe`, with a deliberately broken shell script: `wait-for-ci` fails on `CI / validate (push)` and `sync-metadata` is skipped. Reverted; run 11124 is green |

`iac-node-forge-winui3` got its description in the corrections of 2026-11-26 (issue 380), and its
GitHub mirror still had none on 2026-11-27: an edit alone copies nothing. After the manual start,
Gitea and GitHub were read back and are equal (description and topics). `iac-node-forge` and
`iac-node-forge-py` had no description on GitHub either and were left as they are.

## Evidence of tasks 7 and 8

| Criterion | Evidence |
| --- | --- |
| 5 | Run 11120 of `scratch-ci-probe`, its description emptied for the test and restored after it: `::warning::[description] The description of TirSystem/scratch-ci-probe is 0 characters; search engines need 21 to 120 for this repository.` The run is green |
| 7 | The answer of task 5; the guides name the push and the manual start (`guides/onboarding.md`) |
| 9 | Release 4.1.0: tag `v4.1.0`, its release page and `v4` read back at `aafc257`. The patch 4.1.1 (task 8) was released the same way at `4fd369a` |
| 10 | Before: run 11126 of `iac-node-forge-winui3` stops in `wait-for-ci` with `TypeError: 'NoneType' object is not iterable`. After 4.1.1: run 11135 reports the four `CI` statuses as not reported, `wait-for-ci` is green and `sync-metadata` copies |

Run 11135 still ends red: on a manual start the job `release` runs also where there is no
`CHANGELOG.md` and fails with `Cannot read CHANGELOG.md`. Nothing is released and the other jobs
are not affected. This is not part of this milestone and is left as follow-up work.

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[MIL-002]: ./mil-002-onboarding-and-operations.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[RC-118]: ../sqa/reviews/rc-118-mil-023-pp-001.md
[RC-122]: ../sqa/reviews/rc-122-mil-023-task-8.md
[RC-124]: ../sqa/reviews/rc-124-mil-023-evidence.md
[e68a0dc]: https://git.tirsystem.com/TirSystem/git-workflows/commit/e68a0dc43b0c56d2caeb3002aa564199f40d0e8b
[52383ec]: https://git.tirsystem.com/TirSystem/git-workflows/commit/52383ec582210d22fcb5de4519b8502033065ad0
[37bde07]: https://git.tirsystem.com/TirSystem/git-workflows/commit/37bde0761fe758239e01eb361d62abd45b988564
[2cd6c7a]: https://git.tirsystem.com/TirSystem/git-workflows/commit/2cd6c7a43f59517a182e15980d4b63945534caa8
