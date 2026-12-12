# ADR-0017: Release of any repository as a scoped workflow

## Metadata
| Key | Value |
| --- | --- |
| ID | ADR-0017 |
| CrossReference | [MIL-018], [MIL-020], [MIL-017], [ADR-0006], [ADR-0007], [ADR-0016], [RC-107], [ADR-0019], [MIL-040] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-11-23 | Proposed | Jens Tirsvad Nielsen | S01 | Pointer row (RC-117 action): ADR-0019 replaces the file layout of this decision: the workflow file `release.yml` is replaced by the job `release` of the scoped `cd.yml` and the pull request check `release-check` of `ci.yml`; the release rules and the secret stand | [43cc2f5] |
| 2026-12-12 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Amendment: a manual start of `CD` is a dry run unless the input says to apply (MIL-040); accepted as stand-in, autonomous mode; Go in RC-184 | [1e5cfe8] |

Allowed Status values: `Proposed`, `Accepted`, `Rejected`, `Deprecated`, `Superseded by ADR-NNNN`.

---

## Context

`release.yml` releases this repository only. It creates the version tag, the
release page from the changelog entry and the major tag, after it has checked
that the commit is the tip of `main`, that the run `Validate workflows /
validate (push)` is green and that the changelog has an entry ([ADR-0006],
[ADR-0007]). The framework repository makes its tag and page by hand. [ADR-0007]
let the run use its own token and named the secret `TOKEN_FOR_GITEA_RELEASE` as
the fallback if that token could not write tags; the working tree of this
repository has already dropped the fallback from the workflow.

Read from the code and the changelogs of two repositories on 2026-10-29:

| Fact | Where it comes from |
| --- | --- |
| The script has the branch `main` and the status `Validate workflows / validate (push)` as defaults | `tools/release.py` |
| The changelog tool reads `## [1.2.0] - 2026-10-21` only | `tools/changelog.py` |
| The framework repository writes `## 0.18.0 (2026-10-28)` headings and `## Unreleased` | `framework/CHANGELOG.md` (the submodule at v0.18.0) |
| The major tag `vN` is moved for the highest version of a major, including `0.x` | `plan_tags` in `tools/release.py` |
| The calls made: read the branch, the commit status and the tags; create the release page; delete and create the major tag | `tools/release.py` |
| Whether the token of a scoped run can write a tag or a page | not known; [MIL-018] task 1 verifies it, and the decision below does not depend on it |

Options:

1. **Keep a release workflow per repository.** A copy to keep current in each
   repository, and the framework repository still has none.
2. **A scoped workflow with the token of the run.** Nothing to store, but a
   scoped workflow runs in repositories where that token may not write tags,
   and what it can write differs by repository.
3. **A scoped workflow with a dedicated token `TOKEN_FOR_GITEA_RELEASE`, no
   fallback.** One behaviour everywhere; the token is a secret to store and
   rotate.
4. **Release by hand.** What the framework repository does today; the checks are
   not enforced.

## Decision

A repository is released by the scoped workflow
`.gitea/scoped_workflows/release.yml`, started when the changelog changes on
the default branch (see the amendment below) or by hand to retry, which writes
with the organization secret `TOKEN_FOR_GITEA_RELEASE` and refuses to run
without it.

The rules that follow from it:

- **Start:** a push to the default branch that changes `CHANGELOG.md`, or a
  start by hand. There are no inputs: the version is the newest numbered entry
  of the changelog (see the amendment below). The group `release` queues runs
  and never cancels one.
- **The secret is required, with no fallback** to the token of the run or to any
  other secret. A run without it ends as `[configuration]` and names the secret.
  It is a Gitea token with the scope `write:repository`, owned by a dedicated
  user, stored as an organization secret by S03 and approved by S05; it is
  rotated on the schedule of the credentials guide. It is read in the
  environment of the one step that runs the script and never appears on a
  command line. The workflow itself has `permissions: contents: read`.
- **The calls** are `GET` of the repository (the default branch), the branch, the
  status of the commit and the tags; `POST` of the release page and of the major
  tag; `DELETE` of the major tag. A test compares them with the guide.
- **The workflow refuses** a commit that is not the tip of the default branch
  (read from the API, not assumed to be `main`; a push skips it, see the
  amendment), a red status `Validate / validate (push)` ([ADR-0016]) or one that
  is still pending or missing after the wait, a changelog without an entry for
  the version and a tag that exists for a version named by hand. Each refusal
  is `[validation]`.
- **Both changelog formats are read:** `## [1.2.0] - 2026-10-21` and
  `## 0.18.0 (2026-10-28)`; the unreleased heading is `## Unreleased` or `## [Unreleased]`.
- **The major tag** `vN` exists from version 1.0.0 only: a `0.x` release makes
  none. It moves only for the highest version of its major, so a patch of an
  older major never moves it. Exact tags are never moved.
- **The release page is the only destination** ([ADR-0007]); its body is the
  changelog entry.
- The script is a file of this repository, fetched at the current major tag
  ([ADR-0005]).
- `.gitea/workflows/release.yml` is removed; the next release of this
  repository is a new major version, because the removed workflow and the
  required secret are breaking.
- [ADR-0006] (the default branch and the major tag from 1.0) and [ADR-0007] (the
  token is the dedicated secret, not the token of the run) are amended; each
  gets a row that points here.

## Amendment: the release starts when the changelog changes (MIL-020)

The decision above started the release by hand, with a version and a dry run.
The two releases made with it (this repository 3.1.0 and the framework 0.19.1)
each needed a person to open the Actions page, fill in a form and run the
workflow twice, and the first attempts failed on the form and on a status name.
The changelog already says which version exists, and its pull request check
([ADR-0006]) and the approval of S01 in that pull request keep it releasable.

Options:

1. **Keep starting by hand.** Nothing changes; every release stays two manual
   runs.
2. **Start on a push that changes `CHANGELOG.md` on the default branch.** The
   merge of the changelog is the reviewed, deliberate step, and the run needs no
   form.
3. **Start on a schedule that looks for an entry without a tag.** A release
   comes later than its merge, and the schedule runs in every repository
   whether or not its changelog changed.

Decision: option 2. The workflow has the triggers `pull_request` (the changelog
check, as before), `push` with `paths: CHANGELOG.md`, and `workflow_dispatch`
with no inputs, to retry a release that failed. The rules:

- **The version is read, not given.** It is the newest numbered entry of the
  changelog. If its tag exists, there is nothing to release: the run ends green
  and writes nothing, so an edit that adds no entry, and a second run, are safe.
  A version named by hand (the setting `RELEASE_VERSION` of the script, kept for
  tests) whose tag exists is still refused.
- **The release waits for the validation of the same commit.** On a push the run
  `Validate / validate (push)` starts at the same time, so a status that is
  missing or pending is waited for, up to 600 seconds by default
  (`RELEASE_VALIDATION_WAIT_SECONDS`). A red status stops the release at once, and
  a status that is still pending or missing after the wait stops it as
  `[validation]`.
- **A push that is no longer the tip is skipped.** A newer commit has its own
  run; the older run ends green with a message and writes nothing. A start by
  hand from a commit that is not the tip is refused, as before.
- **Only the default branch releases.** The step runs on a push when the ref is
  the default branch named in the event.
- **The dry run is removed.** The check on the pull request, which runs
  `changelog.py check` without a secret, takes its place: the changelog is
  valid before the merge. The script keeps the setting `RELEASE_DRY_RUN` for its
  tests; the workflow always writes.
- The secret, its scope, the calls made and the permissions are unchanged.

## Amendment: a manual start is a dry run (MIL-040)

A manual start of `CD` runs every job, so it could release, publish a wiki or change a repository's
description without anyone meaning to. The input `dry_run`, which exists for the milestone sync and
defaults to true, now applies to the jobs `release`, `publish-wiki` and `sync-metadata` as well: each
prints what it would do and writes nothing. Clearing the box applies, and a push applies as before.
This brings back a dry run of the release, which the amendment of MIL-020 removed from the workflow;
the release still has no version input. The scripts read the setting from the release that carries
them, so `cd.yml` passes it only from then ([MIL-040] criterion 6).

## Consequences

**Positive:**

- Any repository can be released the same way, with the same checks, and the
  framework repository stops releasing by hand.
- The release is refused when the repository is not green, wherever it is.
- The token is described once, with its scope, owner and rotation.
- A release needs one merge and no run by hand, and a retry or a second push of
  the changelog is safe (the amendment).

**Negative:**

- A secret that can write tags and release pages in every repository of an
  organization is a high-value target; a repository's workflow files or a
  collaborator who can start a scoped run can use it. It is limited by being
  organization-scoped per organization and by the dedicated user, and the
  concern is recorded for S01.
- A release in a repository without `Validate / validate (push)` is refused until
  [MIL-017] is released and has run there.
- A breaking change for the callers of the old workflow: a new major version.
- The workflow fetches its script at a major tag, so the script and the
  workflow in `main` must be released together.
- A merged changelog releases without a person starting it, so a wrong or early
  entry is released. The safeguards are the review of the changelog in its pull
  request (the check `Release / release (pull_request)` and the approval of S01)
  and the wait for a green validation; a faulty release is undone as the release
  guide says.

## Affected Artifacts

- [MIL-018] — the milestone this decision belongs to.
- [MIL-020] — the milestone of the amendment: the release starts on a changelog change.
- [MIL-017] — supplies the status that is required.
- [ADR-0006] — amended: the default branch and the major tag from 1.0.
- [ADR-0007] — amended: the token is the dedicated secret.
- [ADR-0016] — fixes the name of the status.
- [ADR-0019] — replaces the file layout of this decision; what stays is listed in its Decision.

---

[MIL-018]: ../milestones/mil-018-scoped-release-workflow.md
[MIL-020]: ../milestones/mil-020-release-on-changelog-change.md
[MIL-017]: ../milestones/mil-017-scoped-validation-workflow.md
[RC-107]: ../sqa/reviews/rc-107-adr-0017-amendment.md
[ADR-0005]: ./adr-0005-quality-check-contract.md
[ADR-0006]: ./adr-0006-release-process-and-version-pinning.md
[ADR-0007]: ./adr-0007-release-publish-destination.md
[ADR-0016]: ./adr-0016-scoped-validation-workflow.md
[ADR-0019]: ./adr-0019-ci-and-cd-scoped-workflows.md
[43cc2f5]: https://git.tirsystem.com/TirSystem/git-workflows/commit/43cc2f5e4b24d3252eaccb6741e43484826531a3
[MIL-040]: ../milestones/mil-040-devsecops-supply-chain-and-dry-run.md
[1e5cfe8]: https://git.tirsystem.com/TirSystem/git-workflows/commit/1e5cfe87681e14c85e235a77cd7638f1fa603f4e
