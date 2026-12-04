# The English comments check is a job of the scoped CI

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-026 |
| CrossReference | [BC-001], [US-001], [MIL-013], [MIL-021], [ADR-0012], [ADR-0019] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-03 | Deprecated | Jens Tirsvad Nielsen | S01 | Evidence of task 5 (criteria 3, 7 and 8): the job read back on `repo-foundry` and the `CD` run on `main` after the merge; the test pull requests closed and their branches deleted | [4250d2c] |
| 2026-12-04 | Accepted | Jens Tirsvad Nielsen | S01 | Evidence of task 8 (criteria 9 and 11): release 4.3.0 and 4.2.0 read back, the branch rules read back unchanged, the job read back on `repo-foundry` at 4.3.0 | [a17b681] |

---

## Purpose

Decide whether, and how, the English comments check of [MIL-013] becomes a job of the scoped `CI`
(`.gitea/scoped_workflows/ci.yml`) that runs after `secret-scan`, so that every pull request in the
organisation is checked without a caller file, and its status reads
`TirSystem/git-workflows: CI / english-comments (pull_request)` next to the other four.

Today the check is a reusable workflow (`.gitea/workflows/english-comments.yml`) that each
repository calls by `uses:`. This repository calls it from `validate-workflows.yml`, so the check
shows as `Validate workflows / english-comments` and `English comments / english-comments`, two
entries of one run, outside the `CI` that [ADR-0019] made the one place for checks. The same
decision recorded there ("a merge to `main` changes every repository at once") applies here, so the
plan settles the effect on other repositories before a line of the workflow is written.

Two questions are the user's to decide, and the plan carries a recommendation for each:

1. **Report first or block at once.** A scoped job that fails turns the `CI` of every repository red
   on its first Danish or Malay comment. The changelog counts "a changed meaning of pass or fail" as
   Breaking (a new major version). Recommendation: the job reports the findings and the comment on the
   pull request but ends green (a warning, as the description check of [MIL-023] does); a later
   milestone makes it blocking after the report has been read in every repository.
2. **Who is checked.** A scoped job has no `with:` inputs. Recommendation: every repository with
   comments in the source languages of [ADR-0010] is checked; a repository whose language rule differs
   opts out with a file it tracks, and the settings the reusable workflow takes as inputs (excluded
   paths, allowed words, threshold) come from files of the repository, with the defaults of the
   workflow when there is none.

## Deliverable

- The decision, recorded as an amendment of [ADR-0019] and a pointer row in [ADR-0012]: where the
  check lives, how a repository opts out and sets its words, report-only or blocking, and what happens
  to the reusable workflow.
- A job `english-comments` in `ci.yml`: `needs: secret-scan`, pull requests only, side by side with
  `validate`, `opengrep` and `release-check`, and its script as a file under `tools/` that the
  reusable workflow shares, so there is one implementation.
- The call in `validate-workflows.yml` removed, and `guides/repository-settings.md` describing the
  required checks as the patterns of the rules on the host, which already cover the new job.
- Offline tests, the guides, the README, `guides/adoption-rules.md`, the wiki pages in three languages,
  the changelog entry and a release.

Not in this milestone: making the job blocking, removing the reusable workflow (existing callers at
`v2` to `v4` keep working), a change to the detector or its threshold ([ADR-0012]), and `cd.yml`
(the `CD` waits for the four push statuses; this job runs on pull requests only).

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The repositories that call `english-comments.yml`, the `ref` each uses, the inputs each passes and whether the check is required in their branch protection are listed in this document | The list is read back from the host, repository by repository, and dated | The list is from memory, or a repository is missing |
| 2 | The facts the job depends on are found out on a scratch repository with no caller: the job sees the pull request number, author and base branch; the checkout can fetch the base branch; a scoped job with `pull-requests: write` can write and update one comment with the token of the run; the status is named `CI / english-comments (pull_request)`; the job is skipped on a push; a repository with a caller of its own gets one comment, not two | Each fact has a run and its evidence written here | A fact is assumed, or a second comment appears |
| 3 | On a pull request that adds a Danish comment, the job reports it as `file:line: looks Danish (p)` and one comment on the pull request mentions the author; on a pull request with English comments only it is green and the comment is resolved and mentions no one; when `secret-scan` is red the job is skipped | The three runs are read back on the scratch repository | A behaviour differs from the reusable workflow, or the job runs before the scan |
| 4 | The decision of question 1 holds: in report-only mode a finding leaves the run green, copies nothing, prints no token and no source text beyond the comment line of the finding; the mode is one line of the file that a later milestone changes | Offline tests and the scratch run show a green job with the warning | A run turns red, or a token or a comment text outside a finding is printed |
| 5 | A repository can opt out and set its words without a caller: a repository with the opt-out file has no run of the job (green, "not checked"), and the excluded paths and allowed words of its files change the result as the inputs did | Offline tests for each of the three files and for none | A setting is ignored, or a repository without a file is not checked |
| 6 | The reusable workflow and the job run the same check and report scripts with one set of defaults, and the reusable workflow is not changed; an existing caller at `v2`, `v3` and `v4` behaves as before | The existing offline tests of [MIL-013] pass unchanged, and a new test compares the defaults and the pins of the two | The two differ, or an old test had to change |
| 7 | `cd.yml` is unaffected: `CD / wait-for-ci` waits for the same four push statuses, and a `CD` run on `main` after the merge is green | The run is read back; `cd.yml` and `tools/cd_pipeline.py` are unchanged, and `tests/test_cd_workflow.py` compares the jobs `CD` waits for with the jobs of `ci.yml` that run on a push | `CD` waits for, or fails on, the new job |
| 8 | The call in `validate-workflows.yml` is removed in the same pull request as the job, so this repository's pull requests show one `english-comments` check, not two | A pull request of this repository shows `CI / english-comments (pull_request)` only | Two entries, or none |
| 9 | `guides/repository-settings.md` describes the required checks as the rules on the host have them: the patterns `TirSystem/git-workflows: *` and `*CI / *(pull_request)`, which cover the new job, and no branch protection is changed | The guide matches the rules listed under task 1, and the rules read back unchanged after the release | The guide names checks one by one that no rule names, or a rule is changed |
| 10 | The guides, the README table and count, `guides/adoption-rules.md` (the rows English comments and CI), the wiki pages in three languages and the changelog describe the job, its opt-out and the report-only mode, and none claims that a repository must write a caller | The offline tests pass, `python tools/build_wiki.py --check` is clean and `CI` is green | A document contradicts the behaviour, or a check fails |
| 11 | The change is released by merging the changelog, as two minor versions: the script of task 4 first, then the job and its documents | The tag, the release page and the major tag `v4` are read back through the API | A release made by hand, or `v4` not moved |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-013] | The reusable workflow, the script `tools/english_comments.py`, the reporting script and their tests that the job reuses |
| [MIL-021], release 4.0.0 (delivered 2026-11-22) | `ci.yml`, its jobs and status names, and the staged switch-over that this milestone follows in small |
| [ADR-0019] | The layout of `CI`, the facts about scoped workflows, and the rule that a merge changes every repository at once |
| [MIL-023] | The model for a check that warns and stays green, and for the facts to find out first |
| S01 | Decides questions 1 and 2, provides the scratch repository and merges the changelog entry |

## Traceability

| Business Case objective / KPI / user story | Reference |
| --- | --- |
| O7 (a shared workflow checks that comments in source code are written in English, and tells the author) | [BC-001] |
| O9 (one `CI` for the checks of a pull request, and a credential stops it first) | [BC-001] |
| User stories | [US-001] (no new story: the tasks are technical; the check is used by the authors of pull requests) |

## Ownership

| Role | Stakeholder ID (SA) |
| --- | --- |
| Owner | S05 |
| Approving reviewer | S01 |

## Target Date

2026-12-11 — proposed by the author, nine days from 2026-12-02; the Business Case sets no deadline
and the date is inside the plan window, whose last decision is 2026-12-26 ([PP-001]); accepted by S01 in chat on 2026-12-02.

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | List who calls the check today | Read from the host, for every repository of the organisation, the workflow files that call `english-comments.yml`: the `ref`, the inputs (`scope`, `exclude`, `allowed-words-file`, `threshold`) and whether the check is a required status in the branch protection. Write the list, dated, in this document (criterion 1). It decides what the opt-out and the settings files must cover and which repositories would double-run. | No | |
| 2 | Find out what a scoped job can do on a pull request | On the scratch repository, with no caller, run a temporary scoped job on a pull request and record: the pull request number and author in the event, a checkout with the base branch, one comment written and then updated with `pull-requests: write` and the token of the run, the status name, the skip on a push, and what a repository that also calls the reusable workflow gets (one comment or two). Remove the probe afterwards (criterion 2). Needs S01 for the scratch repository. | No | |
| 3 | Decide and record | With the facts of tasks 1 and 2, write the amendment of [ADR-0019] and the pointer row in [ADR-0012]: where the job lives, report-only or blocking, the opt-out file and the settings files, the fate of the reusable workflow, and the effect on the other repositories. Review it and wait for S01 to accept it before any workflow change. | No | |
| 4 | Share one script between the reusable workflow and the job | Write `tools/english_comments_job.py`, the steps of the job (install the detector in a virtual environment, run `tools/english_comments.py`, tell the author with `tools/english_comments_report.py`, set the outcome by the mode), which reads the three settings files. The reusable workflow is not changed (S01, 2026-12-03), so an existing caller behaves as before; a test keeps its defaults and pins equal to the script's. Released on its own as a minor version, so `v4` has the script before task 5 (S01, 2026-12-03). Offline tests for criteria 4 to 6; no long `run:` block (`QC-WF-001` criterion 20). | No | |
| 5 | Add the job and remove the duplicate call | Add `english-comments` to `ci.yml` (`needs: secret-scan`, pull requests only, the permissions of the reusable workflow, the script fetched at `v4`), remove the call in `validate-workflows.yml`, and extend the workflow tests. Run it on the scratch repository for criterion 3, and check that `CD` is unchanged (criteria 7 and 8). | No | |
| 6 | Update the required checks, with a dry run | Describe in `guides/repository-settings.md` the patterns the rules use (`TirSystem/git-workflows: *`, `*CI / *(pull_request)`) instead of the four names, and that a new `CI` job is required by them from its merge. No branch protection and no `tools/migrate_required_checks.py` change (criterion 9). | No | |
| 7 | Describe it | `guides/english-comments.md`, the README table and count, `guides/adoption-rules.md`, the wiki pages in three languages, the project plan row and the changelog entry under Added (criterion 10). | No | |
| 8 | Release a minor version | The second minor release of this milestone, after the one of task 4. Merging the changelog entry releases it; read the tag, the release page and `v4` back, and open a pull request on the scratch repository and one on this repository to see the check run (criterion 11). | No | |

## Evidence of task 1

Read on 2026-12-02 through the API, with a token that sees the 14 repositories of the organisation
`TirSystem` (7 of them are public). For each repository the files under `.gitea/workflows/` and
`.github/workflows/` of the default branch were searched for a call of `english-comments.yml`, and
the branch protection rules were read.

| Repository | Calls `english-comments.yml` | Required status checks of the default branch |
| --- | --- | --- |
| `git-workflows` | `validate-workflows.yml`, at `@v3`, no inputs | `TirSystem/git-workflows: *` |
| `iac-node-forge` | no | `TirSystem/git-workflows: *` |
| `iac-node-forge-py` | no | `TirSystem/git-workflows: *` |
| `iac-node-forge-winui3` | no | `TirSystem/git-workflows: *` |
| `IaC.server-setup-4-linux` | no | no rule |
| `license-key-guard` | no | `TirSystem/git-workflows: *` |
| `repo-foundry` | no | `*CI / *(pull_request)` |
| `repo-foundry-c` (archived) | no | `TirSystem/git-workflows: *` |
| `sitemap-c` | no | `TirSystem/git-workflows: *` |
| `sports-club-management` | no | `TirSystem/git-workflows: *` |
| `sqa-and-qc` | no | `TirSystem/git-workflows: *` (rule `main`; a second rule, `Protect main branch`, checks no status) |
| `sqa-qc-checklists` | no | `TirSystem/git-workflows: *` |
| `sqa-qc-framework` | no | `TirSystem/git-workflows: *` |
| `Tirsitemap4Win` | no | no rule |

What follows from it:

- **One caller, no double run elsewhere.** Only this repository calls the check, from the job that
  task 5 removes. No other repository can get two comments, and no inputs other than the defaults are
  in use, so the settings files of task 4 have no existing values to carry over.
- **The check is required at once where the rules use a pattern.** Eleven repositories require
  `TirSystem/git-workflows: *` and `repo-foundry` requires `*CI / *(pull_request)`; both patterns
  match `TirSystem/git-workflows: CI / english-comments (pull_request)`. The job is therefore a
  required check in twelve repositories from the merge of task 5, with no change to a rule. A red job
  would block every merge there, which makes report-only mode (question 1) a condition of task 5,
  not only a preference.
- **Criterion 9 and task 6.** No rule names the four `CI` checks one by one, as
  `guides/repository-settings.md` describes; the patterns already cover a fifth job. S01 decided on
  2026-12-02 that task 6 only brings the guide in line with the rules on the host: no rule and no
  `tools/migrate_required_checks.py` change.

## Evidence of task 2

Run on 2026-12-02 with a temporary scoped workflow, `.gitea/scoped_workflows/probe-english-comments.yaml`
(pull request 425, merged as `26aaf66`), on `TirSystem/repo-foundry`, which S01 chose as the scratch
repository. The probe started only for the base branch `probe-english-comments`, created from `main`
for this, and its job also tested the repository name, so no other repository ran it. Test pull
request 209 (`probe-english-comments-test` into `probe-english-comments`) added a Python file with one
Danish comment; a second commit added another. The pull request is closed unmerged.

| Fact | What the host showed |
| --- | --- |
| The event fields | `gitea.event.pull_request.number` 209, `gitea.event.pull_request.user.login` `Tirsvad`, `gitea.base_ref` `probe-english-comments`, `gitea.api_url` `https://git.tirsystem.com/api/v1` |
| The checkout with the base branch | `actions/checkout@v4.2.2` with `fetch-depth: 0` fetched both branches; `english_comments.py check --scope changed --base origin/probe-english-comments` saw only the changed file |
| The check | `probe_english_comments.py:4: looks Danish (1.0)` as an `::error::` line; on the second commit lines 4 and 9 |
| Report-only | The check step ended `failure`, the warning step printed `check outcome failure`, and the job ended `success` |
| One comment, written and updated | `english_comments_report.py` with `REPORT_TOKEN: ${{ gitea.token }}` and `pull-requests: write` wrote one comment as `gitea-actions`, mentioning `@Tirsvad`, with the marker `<!-- english-comments-check -->`; the second run updated the same comment (created 14:25:56, updated 15:11:13) to 2 findings, and no second comment was written |
| The status name | `TirSystem/git-workflows: Probe English comments / english-comments (pull_request)`, so the job in `ci.yml` gets `TirSystem/git-workflows: CI / english-comments (pull_request)` |
| The skip on a push | Creating the branch started run 11318 (`push`, `probe-english-comments`), which ended `skipped` by the job's `if` |
| The time | About 45 seconds a run from the job start to its end; the checkouts, the install of the detector and the check take about 30 seconds of it |
| One comment or two | Answered by task 1: no repository other than this one calls the reusable workflow, and both use the same marker, so a repository gets one comment |

What follows from it: a scoped job can do on a pull request what the reusable workflow does, with
the run's own token and no secret, so task 4 needs no `REPORT_TOKEN` for the job. The other checks of
`ci.yml` ran beside the probe on pull request 209 and were all green, which shows the probe did not
change them.


## Evidence of task 5

Read on 2026-12-03, after pull request 429 was merged as `3a3097d`. The job `english-comments` of
`ci.yml` ran from `main` on `TirSystem/repo-foundry`, the scratch repository, which has none of the
three settings files. Two test pull requests into `main` added a Python file; both are closed
unmerged and their branches deleted.

| Case | What the host showed |
| --- | --- |
| A Danish comment (pull request 234, `ab6715b`) | `CI / english-comments (pull_request)` green in 55 s; the log has `Installed langid==1.1.6 numpy==2.4.6`, `::warning::probe_english_comments.py:4: [english-comments] looks Danish (0.98): "..."` and `::warning::[english-comments] The pull request adds comments that do not look like English (listed above). The job is report-only and ends green.`; one comment (23777) by `gitea-actions` mentions `@Tirsvad` and lists `probe_english_comments.py`, line 4, `da 0.98`. The other four jobs were green |
| The comment rewritten in English (pull request 234, `fda17e3`) | The job green in 54 s; the same comment 23777 updated to "The **English comments** check passes: every checked comment is in English.", with no mention and no second comment |
| A red `secret-scan` (pull request 237, `4589036`, a made-up `ghp_` token and a Danish comment) | `CI / secret-scan` failed; `english-comments`, `validate`, `opengrep` and `release-check` skipped; no comment was written |
| `CD` on `main` after the merge (criterion 7) | `CD / wait-for-ci` waited for `CI / secret-scan`, `validate`, `opengrep` and `release-check` of `3a3097d` and was green; every `CD` job ended green or skipped. `CI / english-comments (push)` reported `skipped` |
| One check in this repository (criterion 8) | `validate-workflows.yml` no longer has the job; the pull request that records this evidence is the first one of this repository after the merge, and its checks are read there: `CI / english-comments (pull_request)` only. The rule `TirSystem/git-workflows: *` requires it |

What follows from it: the job behaves as the reusable workflow does, report-only, with the run's token
(criterion 3), and `CD` is unaffected (criterion 7). The opt-out file has offline tests (criterion 5);
it is not read back on the host here.

## Evidence of task 8

Read on 2026-12-04 through the API, after pull request 433 (the changelog entry of 4.3.0) was merged
as `8e1b86b`. The job `release` of `CD` made the release; nothing was tagged or published by hand.

| Fact | What the host showed |
| --- | --- |
| Release 4.3.0 (criterion 11) | The tag `v4.3.0` and the major tag `v4` both point to `8e1b86b`; the release page `v4.3.0` is published (not a draft, not a pre-release) at 05:57:36 with the text of the 4.3.0 entry. `CD / wait-for-ci` waited for the green `CI` run 11538 of `8e1b86b`, then `CD / release (push)` was green |
| Release 4.2.0, the first of this milestone (criterion 11) | The tag `v4.2.0` points to `0796622`; its release page is published (not a draft, not a pre-release) on 2026-12-03 at 03:45:47. `v4` has since moved on to 4.3.0 |
| The branch rules (criterion 9) | The 14 repositories of the evidence of task 1 have the same rules: `TirSystem/git-workflows: *` in eleven, `*CI / *(pull_request)` in `repo-foundry`, none in two (now named `iac-server-setup-4-linux` and `tirsitemap-4-win`). A fifteenth repository, `schema-json`, created after task 1, requires `*CI / *(pull_request)`, which also covers the job. No rule was changed by this milestone |
| The job at 4.3.0 on `repo-foundry` | Test pull request 282 (`1c551ad`) added a Python file with one Danish comment; the repository has none of the three settings files. `CI / english-comments (pull_request)` was green in 1 min 7 s; the log has `Installed langid==1.1.6 numpy==2.4.6`, `::warning::mil026_task8_test.py:5: [english-comments] looks Danish (1.0): "..."` and the report-only line; one comment by `gitea-actions` mentions `@Tirsvad` and lists the file, line 5, `da 1.0`. The other four jobs were green. The pull request is closed unmerged |
| The job in this repository | The pull request that records this evidence shows `CI / english-comments (pull_request)`, read there |

One thing seen on both release commits, not caused by this milestone: when `CD` pushes the release
tags, the host writes a `skipped` status without a run link for every job of `CI` on that commit,
over the green ones. `CD` reads the statuses before the tags exist, so the release is not affected.

What follows from it: the change is released by merging the changelog, as two minor versions, and
`v4` moved each time (criterion 11); the rules on the host match `guides/repository-settings.md` and
are unchanged (criterion 9).

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[MIL-013]: ./mil-013-english-comments-check.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[MIL-023]: ./mil-023-repository-description-length.md
[PP-001]: ../project-plan.md
[ADR-0010]: ../adr/adr-0010-code-metrics-badges-contract.md
[ADR-0012]: ../adr/adr-0012-english-comment-detection.md
[ADR-0019]: ../adr/adr-0019-ci-and-cd-scoped-workflows.md
[4250d2c]: https://git.tirsystem.com/TirSystem/git-workflows/commit/4250d2c7a4cb74dfaac2b6980558382b29e3cff8
[a17b681]: https://git.tirsystem.com/TirSystem/git-workflows/commit/a17b681f3eeb184fd467d444c766aff944c0c3a9
