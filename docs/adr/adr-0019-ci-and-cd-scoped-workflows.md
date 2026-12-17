# ADR-0019: CI and CD as two scoped workflows, with a credential scan first

## Metadata
| Key | Value |
| --- | --- |
| ID | ADR-0019 |
| CrossReference | [MIL-021], [ADR-0015], [ADR-0016], [ADR-0017], [ADR-0018], [ADR-0013], [BC-001], [MIL-023], [RC-117], [MIL-026], [ADR-0012], [RC-129], [MIL-034], [RC-169], [MIL-044], [RC-194] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-07 | Deprecated | Jens Tirsvad Nielsen | S01 | Amendment: a `skipped` status with no run does not replace an earlier one of the same name (MIL-034 task 1); accepted by S01 in chat on 2026-12-07 with the plan | [a1a881f] |
| 2026-12-18 | Accepted | Jens Tirsvad Nielsen | S01 | Amendment: language detection moves out of `secret-scan` into the job `detect`, and the CD waits for `CI / detect` (MIL-044 task 1); reviewed in RC-194, S01 accepted the five choices in chat on 2026-12-18 | [1f04458] |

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

Amendment of 2026-12-03, the English comments check ([MIL-026]). The check of [ADR-0012] is a
reusable workflow that a repository calls by `uses:`. Only this repository calls it (task 1 of
[MIL-026], read from the host on 2026-12-02), so the other thirteen repositories are not checked,
and here it shows as two entries outside `CI`. Eleven repositories require `TirSystem/git-workflows: *`
and `repo-foundry` requires `*CI / *(pull_request)`; both patterns match any new `CI` job, so such a
job is a required check in twelve repositories from its merge. A probe on `repo-foundry` (task 2 of
[MIL-026], 2026-12-02) showed that a scoped job sees the pull request number, author and base branch,
fetches the base branch, and writes and then updates one comment with the run's own token, with no
secret; the status name follows the workflow and job names; a push is skipped by a job `if:`. The
forces are the same as above: a red scoped job blocks every merge in twelve repositories at once, and
the changelog counts a changed meaning of pass or fail as Breaking. The options:

1. **Keep the reusable workflow only.** Nothing changes; the check stays where someone wrote a
   caller, which is one repository.
2. **A job of `ci.yml`, blocking.** Every repository is checked; the first Danish or Malay comment
   anywhere blocks that repository's merges, and the release is a major version.
3. **A job of `ci.yml`, report-only.** Every repository is checked and told; the job ends green, and
   a later milestone makes it block after the reports have been read.
4. **A third scoped file, `english-comments.yaml`.** The same reach as 2 or 3, but its status is
   `English comments / english-comments`, outside `CI`, and it cannot `need` the credential scan.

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
- **A skip with no run** (amendment of 2026-12-07, [MIL-034]). Read on 2026-12-07 on the released
  commit `e97e7e3` (Gitea 28.3.0): `CI / secret-scan (push)` was `success` at 09:38 with the address
  of its run; the push of the tags of the release added the same name at 09:43 with the state
  `skipped` and an empty address, and the combined status answered with that one, so the `CD`
  stopped. A job that skips itself has the address of its run. So: a `skipped` status with an empty
  address does not replace an earlier status of the same name; the newest other status counts. Where
  a name has only such skips, it counts as `skipped` and stops as before. The scripts read every page
  of the statuses of the commit, not the combined status. The rule holds for the wait and for the
  validation check of `release.py`.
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
- **The English comments job** (amendment of 2026-12-03, option 3 of the amendment, decided by S01
  on 2026-12-02 with [MIL-026]). `ci.yml` gets a fifth job, `english-comments`, with
  `needs: secret-scan`, run on pull requests only (a push shows it as skipped), with
  `permissions: contents: read, issues: write, pull-requests: write` and the run's own token. It runs
  the check of [ADR-0012] on the lines the pull request adds, with the defaults of that ADR, and
  writes or updates the one comment that mentions the author (marker
  `<!-- english-comments-check -->`). It is **report-only**: a finding is a warning and the comment,
  and the job ends green; the mode is one setting of the job, which a later milestone changes, as a
  major version. Its status is `CI / english-comments (pull_request)`. The rest follows from it:
  - **Who is checked.** Every repository. A repository opts out with a tracked file
    `.english-comments-off` at its root (one line saying why); the job then ends green as "not
    checked". Two optional files at the root replace the inputs of the reusable workflow:
    `.english-comments-exclude` (one path pattern per line, the `exclude` input) and
    `.english-comments-words` (one allowed word per line, the `allowed-words-file` input). The
    threshold and the minimum of words are not settable by a repository; they are the values of
    [ADR-0012].
  - **One implementation.** The job and the reusable workflow call one script under `tools/` with one
    set of defaults; the reusable workflow keeps its inputs, so a caller at `v2`, `v3` or `v4` behaves
    as before. It is not removed in this milestone. A repository that still calls it gets two checks
    but one comment, because both write under the same marker.
  - **This repository.** The call in `validate-workflows.yml` is removed in the pull request that adds
    the job, so a pull request here shows one `english-comments` check.
  - **The CD.** `wait-for-ci` keeps waiting for the four push statuses of the rules above; the new job
    has no push status that counts, so a release never waits for it.
  - **Branch rules.** No rule is changed: the patterns on the host already require the job.
    `guides/repository-settings.md` is brought in line with the patterns ([MIL-026] task 6).

- **The detect job** (amendment of 2026-12-18, decided by S01 in chat on 2026-12-18 with [MIL-044]).
  The steps that find out which languages a repository uses (C#, Python, C++, Rust) move out of
  `secret-scan` into a job `detect`, so `secret-scan` only scans for credentials. `detect` has
  `needs: secret-scan`, `permissions: contents: read`, publishes the outputs `secret-scan` published
  (`csharp`, `csharp_format`, `csharp_supply_chain`, `python`, `python_format`, `cpp`, `rust`,
  `rust_format`, and the outputs added since) and reads files only: no history, no Gitleaks. Options:
  keep the detection in `secret-scan` (the check named for one thing does three), rename
  `secret-scan` (moves a required check that repositories name by pattern), or the split; the split
  is decided. The rest follows from it:
  - **Order.** A red scan skips `detect` and so every job that needs it. `validate`, `opengrep`,
    `release-check`, `english-comments` and `framework-checks` keep `needs: secret-scan` and run
    beside `detect`. Every language job has `needs: detect` and reads its outputs from `detect`; the
    `always()` conditions test `needs.detect.result == 'success'`.
  - **The CD.** `detect` reports a status on every push, so `wait-for-ci` also waits for
    `CI / detect` (the push statuses are now five), and a red `detect` stops a release.
  - **Branch rules.** No rule is changed: the pattern `TirSystem/git-workflows: *` already requires
    `CI / detect (pull_request)`, and `CI / secret-scan` keeps its name and meaning.
  - **Security.** No secret is added, the permissions are `contents: read`, and the job runs the same
    scripts of `shared-scripts` at `v4` as before; the trust boundary is unchanged. The Gitleaks
    binary is installed only in `secret-scan`.
  - **Cost.** One more job start on `ubuntu-light` per run; task 5 of [MIL-044] times it.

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

**The English comments job (amendment of 2026-12-03):**

- Positive: every pull request in the organization is checked without a caller file, inside `CI`,
  after the credential scan, so a credential in a comment is never sent to the comment of the check.
- Positive: report-only mode keeps every repository's merges open while the reports are read, and the
  release is a minor version.
- Positive: the run's own token is enough, so no secret is added to any repository.
- Negative: report-only means a non-English comment can still be merged; the author is told, nothing
  stops it, until a later milestone makes the job block.
- Negative: the job is required in twelve repositories from its merge. A defect that makes it red or
  hang blocks every merge there until it is fixed forward; `continue-on-error` on the check and the
  comment steps and a timeout of 15 minutes limit that to a defect of the job itself.
- Negative: each pull request in every repository spends about 45 seconds of a runner on it
  (measured in task 2), and the install of the detector reaches the package index on every run; a
  failed install is the one cause that has turned this check red before (pull request 389).
- Negative (security): the job has `issues: write` and `pull-requests: write` on the run's token in
  every repository. It writes one comment and nothing else, and it prints no token and no source text
  beyond the comment line of a finding ([MIL-026] criterion 4). A pull request from a fork may get a
  token that cannot comment; the comment step then fails without failing the job.
- Negative: the settings move from inputs to three files that each repository must know about; a
  repository with a different language rule has to add `.english-comments-off`.

## Affected Artifacts

- [MIL-021] — the milestone this decision belongs to; its tasks 5 to 13 build what is decided here.
- [BC-001] — objective O9 and success criterion 9.
- [ADR-0013], [ADR-0015], [ADR-0016], [ADR-0017], [ADR-0018] — the file layout is replaced; what stays is listed above.
- [MIL-026] — the milestone of the English comments amendment; its tasks 4 to 8 build it.
- [ADR-0012] — the detection method the job runs, unchanged; it gets a row that points here.
- [RC-129] — the review of the English comments amendment.
- [MIL-044] — the milestone of the detect job amendment; its tasks 2 to 5 build it.
- [RC-194] — the review of the detect job amendment.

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
[MIL-026]: ../milestones/mil-026-english-comments-in-ci.md
[MIL-034]: ../milestones/mil-034-ci-result-of-a-released-commit.md
[MIL-044]: ../milestones/mil-044-detect-job-in-ci.md
[RC-194]: ../sqa/reviews/rc-194-adr-0019-detect-job.md
[RC-169]: ../sqa/reviews/rc-169-mil-034-plan.md
[ADR-0012]: ./adr-0012-english-comment-detection.md
[RC-129]: ../sqa/reviews/rc-129-adr-0019-adr-0012.md
[a1a881f]: https://git.tirsystem.com/TirSystem/git-workflows/commit/a1a881fccd31cf6d399f6147623bf9725f1d5621
[1f04458]: https://git.tirsystem.com/TirSystem/git-workflows/commit/1f04458620a0bf58710442be04bf9e78b6245c63
