# MIL-022: The GitHub token of the metadata workflow is TOKEN_FOR_GITHUB_REPO

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-022 |
| CrossReference | [BC-001], [US-001], [MIL-021] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-11-20 | Accepted | Jens Tirsvad Nielsen | S01 | Task 2 decided by S01 in chat: the rename is released together with MIL-021 as 4.0.0; reviewed (RC-114), accepted by S01 in chat on 2026-11-21 | [289aa2c] |
| 2026-11-21 | Proposed | Jens Tirsvad Nielsen | S01 | Task 7 added: the scoped workflow passes both `TOKEN_FOR_GITHUB_REPO` and `PAT_FOR_GITHUB` until 4.0.0, because the script it fetches at v3 still reads the old name (run 10081 of Day 92 failed) | [45a6325] |

---

## Purpose

Rename the secret that the scoped `sync-github-metadata` workflow reads, `PAT_FOR_GITHUB`, to
`TOKEN_FOR_GITHUB_REPO`, with no fallback. The framework names every token
`TOKEN_FOR_<HOST>_<USE>`, and its `templates/.env.example` (release v0.25.0) now has one GitHub token,
`TOKEN_FOR_GITHUB_REPO`, which replaces `PAT_FOR_GITHUB` and RepoFoundry's `GITHUB_PAT`. RepoFoundry
reads that name since the new `.env` format (MIL-034 of that project, merged); this repository
is the one place that still asks for the old name, so one GitHub token would otherwise need two names.
The rename is a renamed secret, so by the rules of `CHANGELOG.md` it is a Breaking entry and a new
major version; the release is decided below with [MIL-021], which is also a major release.

## Deliverable

`tools/sync_github_metadata.py` and `.gitea/scoped_workflows/sync-github-metadata.yml` read the
secret `TOKEN_FOR_GITHUB_REPO` and no longer read `PAT_FOR_GITHUB`; a run without the new secret
stops with a message that names `TOKEN_FOR_GITHUB_REPO` and no value. The framework submodule is
pinned to v0.25.0. The README, the guides, the wiki pages (English, Danish, Bahasa Melayu) and
`CHANGELOG.md` name the new secret; `CHANGELOG.md` has a Breaking entry that tells how to migrate
(create `TOKEN_FOR_GITHUB_REPO` with the same token, then delete `PAT_FOR_GITHUB`). The
organization secret exists under the new name before the change reaches `main`.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The tool reads `TOKEN_FOR_GITHUB_REPO` as the GitHub token, with the same checks as before (only the token string, not empty) | Tests pass | The tool still reads `PAT_FOR_GITHUB`, or reads the new name with another check |
| 2 | `PAT_FOR_GITHUB` is not read and not accepted as a fallback; a run that has only the old secret stops with a message that names `TOKEN_FOR_GITHUB_REPO` | Tests pass | The old name still works |
| 3 | No message, log or error shows the token, under either name | Tests pass | A token appears in output |
| 4 | The workflow file passes the new name from `secrets.TOKEN_FOR_GITHUB_REPO` and the scoped validation accepts it | `validate.yml` is green on the pull request | A red run |
| 5 | The framework pin is v0.25.0, a release tag, and `framework/templates/.env.example` names `TOKEN_FOR_GITHUB_REPO` | Read back with `git -C framework describe --tags` | A pin to an unreleased commit |
| 6 | The README, `guides/`, the wiki pages in three languages (translation headers updated) and the changelog name `TOKEN_FOR_GITHUB_REPO`; the old name appears only in the migration note and the history | A search finds no other use of `PAT_FOR_GITHUB` outside the changelog history, the milestone and review records | A document still tells the reader to create `PAT_FOR_GITHUB` |
| 7 | `CHANGELOG.md` has a Breaking entry for the renamed secret under `## [Unreleased]` and `python tools/changelog.py check` passes | The check passes | A missing or misplaced entry |
| 8 | The organization secret `TOKEN_FOR_GITHUB_REPO` exists before the change is merged, and the metadata run on `main` after the merge is green | The run on the tip of `main` is read back from the host | A run fails with "missing or empty" |
| 9 | The full offline tests pass and `python tools/build_wiki.py --check` is clean | All succeed | A failed test or a stale page |
| 10 | The release is decided and, if made, read back: the Breaking entry is in the changelog of the release that carries it, with the tag, the page and the major tag | S01 decides, and the tag, the release page and the major tag are read back through the API | A release made by hand |

## Dependencies

| Depends on | Reason |
| --- | --- |
| Framework v0.25.0 | `templates/.env.example` has `TOKEN_FOR_GITHUB_REPO`; this repository moves its pin only to that release tag |
| [MIL-021] | It replaces `sync-github-metadata.yml` by the job `sync-metadata` of `cd.yml` and is released as 4.0.0. Task 3 of that milestone writes the job with the new name, so this milestone is done first, or its change is carried into the job |
| S01 | The organization secret is created and the old one deleted in the organization settings by S01; no script and no AI changes a secret |

## Traceability

| Business Case objective / KPI / user story | Reference |
| --- | --- |
| O4 (shared workflows, versioned): a renamed secret is a Breaking change of a versioned workflow | [BC-001] |
| One name for one token across the framework, RepoFoundry and the shared workflows | [US-001] |

## Ownership

| Role | Stakeholder ID (SA) |
| --- | --- |
| Owner | S05 |
| Approving reviewer | S01 |

## Target Date

2026-11-27 — proposed by the author, one week, before the CI and CD files of [MIL-021] are written
(its Target Date is 2026-12-11). S01 confirms or moves the date.

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Move the framework pin to v0.25.0 | Run `bash framework/scripts/update-framework.sh v0.25.0`, which also reinstalls the skills, and commit the pointer; the release already exists, so this is the only step that needs no change of its own. | No | |
| 2 | Decide the release | S01 decides whether the Breaking entry is released alone as the next major version or together with [MIL-021] as 4.0.0, so that consumers migrate once. Record the decision in this milestone before task 3 starts; the default is to release together with [MIL-021]. **Decided by S01 in chat on 2026-11-20: together with [MIL-021], as 4.0.0.** The Breaking entry stays under `## [Unreleased]` until that release. | No | [MIL-021] |
| 3 | Rename the secret in the tool and the workflow | `TOKEN_FOR_GITHUB_REPO` in `tools/sync_github_metadata.py` (header, error message and the read of the environment) and in `.gitea/scoped_workflows/sync-github-metadata.yml`, with no fallback; update `tests/test_sync_github_metadata.py` and add the tests of criteria 1 to 3. | No | |
| 4 | Describe the new name | The README, `guides/credentials.md`, `guides/onboarding.md`, `guides/troubleshooting.md`, the wiki pages `Home`, `Credentials`, `Onboarding` and `Troubleshooting` in three languages (with the translation headers) and the Breaking entry of `CHANGELOG.md`, including the migration steps. Check criteria 5 to 7. | No | |
| 5 | Create the organization secret | S01 creates `TOKEN_FOR_GITHUB_REPO` in the organization settings before the merge (a new token is advised; the value of an earlier token must not be reused if it was shown anywhere), keeps `PAT_FOR_GITHUB` until the run on `main` is green, then deletes it. Done by S01 on the host; the issue closes when the run on `main` is green. | No | |
| 6 | Release | Merge the changelog entry as task 2 decides and read the tag, the page and the major tag back (criterion 10). | No | |
| 7 | Pass both secret names until 4.0.0 | The scoped workflows are delivered from `main`, but `sync-github-metadata.yml` fetches its script at `v3`, which reads `PAT_FOR_GITHUB`, while task 3 made the workflow pass only `TOKEN_FOR_GITHUB_REPO`; every metadata run failed with `PAT_FOR_GITHUB is missing or empty`. Until the 4.0.0 release the workflow passes both names from the organization secrets, with a comment; the 4.0.0 release removes the `PAT_FOR_GITHUB` line, and S01 then deletes that secret (task 5). The tool keeps reading only `TOKEN_FOR_GITHUB_REPO` (criteria 1 and 2 unchanged); the old name in the workflow file is an interim exception to criterion 6 until 4.0.0. | No | |

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[4def421]: https://git.tirsystem.com/TirSystem/git-workflows/commit/4def421a449501efc3456832510feb0283f7e25a
[289aa2c]: https://git.tirsystem.com/TirSystem/git-workflows/commit/289aa2c9055079a5105a0519e348dac9bc4c2544
[45a6325]: https://git.tirsystem.com/TirSystem/git-workflows/commit/45a63255312fabf5b511b2327544941cbddd2feb
