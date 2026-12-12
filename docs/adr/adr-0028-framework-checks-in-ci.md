# The framework's checks as a job of the scoped CI

## Metadata
| Key | Value |
| --- | --- |
| ID | ADR-0028 |
| CrossReference | [MIL-041], [ADR-0019], [ADR-0027], [BC-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-13 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version; accepted as stand-in, autonomous mode; Go in RC-186 | [a9ff980] |

Allowed Status values: `Proposed`, `Accepted`, `Rejected`, `Deprecated`, `Superseded by ADR-NNNN`.

---

## Context

The framework has three static checks: the workflow files (`QC-WF-001`), the security baseline and
the verdicts of the review records. Run by hand they are skipped, so the shared `CI` should run them.
Most repositories hold the framework as the private submodule `framework`; the framework holds the
scripts in `scripts/`.

Options:

1. A job of the scoped `ci.yml`, with a script of this repository that fetches the framework and runs
   the three checks.
2. A workflow file in every repository: copies that drift, and a new repository has none.
3. A step of the job `validate`: that job would need the repository token for the private submodule,
   and its status would mix two different kinds of finding.

## Decision

Option 1.

- `ci.yml` gets the job `framework-checks`, on pull requests only, after `secret-scan`, with
  `contents: read`. The checkout keeps no credential.
- `framework_checks_job.py fetch` gets the submodule `framework` with its own submodules, from the
  fixed address of `TirSystem/sqa-qc-framework` on this instance, not from the address in
  `.gitmodules`. It is the only step with `TOKEN_FOR_GITEA_REPO`, and the token is sent to this
  instance only. In the framework itself it gets the submodule `qc`, also from its fixed address.
- `framework_checks_job.py run` runs `check-workflows.sh`, `check-baseline.sh` and
  `check-reviews.sh` from `framework/scripts/`, or `scripts/` in the framework. All three run; the job
  is red when one is. `actionlint` 1.7.12 is checked against its SHA-256, and PyYAML is pinned.
- A repository without the framework, and a check that its framework version does not have yet, get
  a notice with the reason and stay green.
- No opt-out file: a finding is fixed, or covered by the risk exception the check itself accepts.

Trial of 2026-12-13, the three scripts of framework `main` on the local checkouts of the
organisation's repositories: the workflow and baseline checks found nothing anywhere; the review check
passed or only reported, because only `sqa-and-qc` sets a start number and it has no finding.

## Consequences

- A review record, baseline or workflow that breaks a rule blocks its pull request, from the day a
  repository's framework pin holds the scripts. Until then the job reports the skip.
- A repository with the framework needs `TOKEN_FOR_GITEA_REPO` for the fetch; without it the job is
  red and names the secret. A pull request from a fork gets no secret and is red there.
- The check scripts come from the commit of the framework the pull request pins, so a pull request
  can change which version checks it; a reviewer sees the moved pin.
- The status `CI / framework-checks` is required wherever branch protection requires every status.
- The script is merged and released before the workflow calls it ([MIL-041] criterion 5).

## Affected Artifacts

| Artifact | Effect |
| --- | --- |
| `tools/framework_checks_job.py` | New script |
| `.gitea/scoped_workflows/ci.yml` | New job, after the release |
| `guides/adoption-rules.md`, README, wiki | A row for the job, after the release |

---

[MIL-041]: ../milestones/mil-041-devsecops-framework-checks-job.md
[ADR-0019]: ./adr-0019-ci-and-cd-scoped-workflows.md
[ADR-0027]: ./adr-0027-python-supply-chain-in-ci.md
[BC-001]: ../business-case.md
[a9ff980]: https://git.tirsystem.com/TirSystem/git-workflows/commit/a9ff980bbec123f451c3726667c3fe41308c431d
