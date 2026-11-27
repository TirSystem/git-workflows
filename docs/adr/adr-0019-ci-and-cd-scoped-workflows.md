# ADR-0019: CI and CD as two scoped workflows, with a credential scan first

## Metadata
| Key | Value |
| --- | --- |
| ID | ADR-0019 |
| CrossReference | [MIL-021], [ADR-0015], [ADR-0016], [ADR-0017], [ADR-0018], [ADR-0013], [BC-001], [MIL-023], [RC-117] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-11-21 | Deprecated | Jens Tirsvad Nielsen | S01 | Initial version; reviewed (RC-117), accepted by the author in chat on 2026-11-21 as stand-in for S01, not independent | [fcd8ce2] |
| 2026-11-27 | Accepted | Jens Tirsvad Nielsen | S01 | Amendment: the daily schedule never starts a run, because Gitea does not support it in a scoped workflow (MIL-023 task 4); accepted by S01 in chat on 2026-11-27 | [52383ec] |

Allowed Status values: `Proposed`, `Accepted`, `Rejected`, `Deprecated`, `Superseded by ADR-NNNN`.

---

## Context

Six scoped workflows run in every repository of an organization: `validate.yml`,
`opengrep.yml`, `release.yml`, `sync-milestones.yml`, `publish-wiki-pages.yml` and
`sync-github-metadata.yml` ([ADR-0013], [ADR-0015] to [ADR-0018]). One push shows up as six
unrelated runs. Nothing shows which one needs which, a failure in one does not stop the others,
and `release.py` waits for `Validate / validate (push)` by polling the commit status. A credential
that is committed is printed by whichever job runs first. [MIL-021] and the objective O9 of
[BC-001] ask for one `CI` and one `CD`, and for a credential scan that comes before everything
else.

What the instance does with a scoped file, tried on 2026-11-21 with two temporary probe files
(pull request 362) in a scratch repository (issue 338):

| Fact | Where it comes from |
| --- | --- |
| A `.yaml` or `.yml` file in `.gitea/scoped_workflows/` of this repository runs in other repositories, read live from `main`: a merge changes every repository at once | the probe ran in `TirSystem/scratch-ci-probe` minutes after the merge, with no change there |
| `needs:` works inside one scoped file; a job `if:` on another job's result works, `always()` included; a job whose `needs` failed is skipped | runs 10100 and 10101 |
| A skipped job is shown as `skipped`, in the job and in the commit status | the same runs |
| The status name is `<repository of the scoped file>: <workflow name> / <job name> (<event>)`; the job part is the `name:` of the job | the commit statuses of those runs |
| `workflow_run` does not start a scoped workflow: the second probe never ran | the run list of the scratch repository three minutes after the first probe ended |
| A scoped run sees the internal address `http://gitea:3000` as `github.server_url` | the log of job 11138 |
| Job outputs from one job to another (needed by a `changes` job) are not yet verified | task 10 of [MIL-021] tries them |
| The script of a scoped file is fetched at the major tag of this repository (`ref: v3`), so a new major tag must exist before a file can name it | the six scoped files today |
| The daily schedule (`17 3 * * *`) belongs to `sync-github-metadata.yml` only | the six files |

Options for the layout:

1. **Keep six files.** Nothing changes; the order stays invisible.
2. **One file, `needs:` between the CI and the CD jobs.** The real graph and no polling, but the
   one name `pipeline` instead of `CI` and `CD`, the CD jobs show as skipped on every pull
   request, and the schedule and a manual start need `always()` conditions on every job.
3. **Two files, the CD started by `workflow_run`.** Does not work for a scoped file (see above).
4. **Two files, the CD polls the commit status of the CI.** `CI` and `CD` as two names, the same
   wait `release.py` uses today, no event the instance does not deliver.

## Decision

The six scoped workflows become two: `.gitea/scoped_workflows/ci.yml`, named `CI`, and
`.gitea/scoped_workflows/cd.yml`, named `CD` (option 4). The first job of `CI` is a
credential scan.

The rules that follow from it:

- **CI jobs.** `secret-scan` first; then `validate`, `opengrep` and `release-check`, each with
  `needs: secret-scan` and nothing else, so the three run side by side and one failing does not hide
  another. Triggers: `pull_request`, `push` to the default branch and `workflow_dispatch`. The
  jobs keep the behaviour, the scripts and the opt-ins of [ADR-0016] (validation), [ADR-0015]
  (OpenGrep) and of the pull request check of [ADR-0017] (the changelog is valid); only their
  place and name change.
- **The credential scan** is `tools/secret_scan.py`: a pinned release of the open-source Gitleaks
  binary, its SHA-256 checked before it runs. The action `gitleaks-action` is not used: it is made
  for GitHub, calls the GitHub API with a GitHub token and, as far as known, needs a licence key
  for organizations there; a Gitea runner has no use for the token and a GitHub token must not
  reach it. The scan reads what a change adds: the commits of a pull request, the commits of a push
  and, only on a manual start, the whole history. Every value is redacted in the output, no value is
  put on a command line, a finding is reported as rule, file and line, and accepted findings are
  kept in a baseline file of the repository. The scan has `permissions: contents: read`, no secret
  and no call outside the instance after the binary is fetched. A run in which the scan is red
  skips the three other jobs.
- **CD jobs.** `changes` reads the paths of the push; then `release` (when `CHANGELOG.md`
  changed), `sync-milestones` (`docs/milestones/**` or `docs/sqa/reviews/**`), `publish-wiki`
  (`docs/wiki/**`) and `sync-metadata` (every push to the default branch), each only for its own
  paths, or on the schedule or a manual start. Triggers: `push` to the default branch, the daily
  schedule `17 3 * * *` and `workflow_dispatch` with the inputs the old workflows had (the dry
  run of the milestone sync, kept as the default for a manual start). Amendment of 2026-11-27: Gitea
  does not support `schedule` in a scoped workflow, so that trigger never starts a run
  ([MIL-023], answer of task 4); a push and a manual start are what run the CD, and what no push published needs a manual start. The jobs keep the behaviour,
  the scripts, the secrets and the opt-ins of [ADR-0017], [ADR-0018] and [ADR-0013], and of the
  metadata sync.
- **How the CD waits.** The first CD job, `wait-for-ci`, polls the commit status of the commit
  it runs for until the contexts `CI / secret-scan`, `CI / validate`, `CI / opengrep` and
  `CI / release-check` (event `push`) are green, up to 600 seconds by default, which a repository
  may set. A red status stops the CD at once; a status that is pending or missing after the wait
  stops it as `[validation]`, and the message names which. Every other CD job has
  `needs: wait-for-ci`, so nothing is released or published from an unchecked commit. On a
  schedule or a manual start a red status stops the CD and a missing one does not (an old commit
  may have no CI run). `release.py` no longer polls; the wait is one function in one script.
- **Status names.** The checks are `CI / <job> (<event>)` and `CD / <job> (push)`, with the
  repository prefix the instance adds. A repository that requires checks on its default branch
  requires the four `CI` jobs on `pull_request`; the `CD` is not required. The old names
  `Validate / validate`, `OpenGrep / opengrep`, `Release / release` and the three others are
  gone.
- **Staged switch-over.** The scoped files are live from `main`, so the order is fixed and no step
  leaves a required check that cannot run:
  1. the scan script and a report-only scan of every repository ([MIL-021] tasks 5 and 6), with
     no workflow yet;
  2. `ci.yml` and `cd.yml` are merged next to the six old files, with different names, so both
     sets run; the old jobs and the new ones are idempotent (a tag that exists, a milestone that
     matches, a wiki that is equal are no-ops), so running both is safe; the files fetch their
     script at `v3`, so the scripts are released first as a minor version;
  3. every repository's branch rules require the new check names next to the old ones, by a script
     with a dry run and the user's go-ahead (task 11);
  4. the six old files are removed, and the old names are removed from the branch rules, in the
     pull request whose merged changelog releases 4.0.0 (the old names are a breaking change);
  5. a follow-up pull request moves the `ref` of the scripts in the two files from `v3` to `v4`,
     because the major tag `v4` exists only after the release and the release itself runs with
     the scripts at `v3`. `v3` is not moved and stays at the last 3.x release.
- **What stays of the earlier decisions.** [ADR-0015]: the engine, the rules, the opt-in by file
  types and the guarantees; the file `opengrep.yml` is replaced by the job `opengrep`.
  [ADR-0016]: the validation, the criteria and the opt-in; the status `Validate / validate` is
  replaced by `CI / validate`. [ADR-0017]: the release rules, the secret
  `TOKEN_FOR_GITEA_RELEASE`, the calls and the amendment of 2026-11-06; the start and the wait for
  the validation move to `cd.yml`. [ADR-0018]: the folder as the opt-in, the sources of the scripts,
  the secrets and the guarantees; the start moves to `cd.yml`. [ADR-0013]: the folder as the
  opt-in and the settings; the start moves to `cd.yml`. Each of these ADRs gets a row that points
  here when its file is removed (task 9), not before, so none points at a layout that does not
  exist yet.

## Consequences

**Positive:**

- The Actions page shows one `CI` and one `CD` per push, with the order of the jobs in each, and a
  failure in `CI` stops the release and the publishing.
- A committed credential stops the pipeline before any other job runs and reads it.
- One wait, in one script, replaces the polling inside `release.py`.
- A change that concerns one thing starts one job: a wiki edit no longer shows a release run.

**Negative:**

- The dependency between `CI` and `CD` is a job that polls, not a graph that Actions draws; the
  instance gives no event to start the `CD` after the `CI`.
- Every required status check in every repository is renamed: a breaking change, released as 4.0.0,
  with a migration of the branch rules in every repository and a window in which both sets of
  files run.
- The `CD` holds a runner while it waits, up to the limit, on every push to the default branch; a runner that takes one job at a time would run the wait and starve the `CI` it waits for, so the wait ends at the limit as `[validation]`, and task 10 of [MIL-021] checks the capacity of the runners first.
- A merge to `main` changes every repository at once; a defect in `ci.yml` blocks every pull
  request until it is fixed forward.
- The credential scan can block work on a finding nobody knew about; the report-only scan and
  the baseline file are there to avoid that, and a finding in old history stays a baseline entry.
- Job outputs between jobs and the path filter by a `changes` job rest on a fact task 10 verifies;
  if it fails, the path decision moves into each job.

## Affected Artifacts

- [MIL-021] — the milestone this decision belongs to; its tasks 5 to 13 build what is decided here.
- [BC-001] — objective O9 and success criterion 9.
- [ADR-0013], [ADR-0015], [ADR-0016], [ADR-0017], [ADR-0018] — the file layout is replaced; what stays is listed above.

---

[MIL-021]: ../milestones/mil-021-ci-and-cd-scoped-workflows.md
[ADR-0015]: ./adr-0015-semgrep-scoped-workflow.md
[ADR-0016]: ./adr-0016-scoped-validation-workflow.md
[ADR-0017]: ./adr-0017-scoped-release-workflow.md
[ADR-0018]: ./adr-0018-scoped-milestone-sync.md
[ADR-0013]: ./adr-0013-wiki-publishing-scoped-workflow.md
[BC-001]: ../business-case.md
[MIL-023]: ../milestones/mil-023-repository-description-length.md
[RC-117]: ../sqa/reviews/rc-117-adr-0019.md
[fcd8ce2]: https://git.tirsystem.com/TirSystem/git-workflows/commit/fcd8ce2550bf64c05d2e02511835e40193bf5651
[52383ec]: https://git.tirsystem.com/TirSystem/git-workflows/commit/52383ec582210d22fcb5de4519b8502033065ad0
