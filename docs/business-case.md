# Business Case: TirSystem Reusable Workflows

## Metadata
| Key | Value |
| --- | --- |
| ID | BC-001 |
| CrossReference | [SA-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-10-29 | Deprecated | Jens Tirsvad Nielsen | S01 | O8 and its scope item, assumption, constraint and risk name OpenGrep instead of Semgrep (ADR-0015); reviewed (RC-099), accepted by the author in chat as stand-in for S01, not independent | [d4901e0] |
| 2026-11-21 | Accepted | Jens Tirsvad Nielsen | S01 | Objective O9 (a credential committed to a repository stops the pipeline before its other checks) with its scope item, success criterion, risk, assumption and constraint (MIL-021 task 1); reviewed (RC-115), accepted by the author in chat on 2026-11-21 as stand-in for S01, not independent | [ec840da] |

---

## Executive Summary

TirSystem repositories are hosted on a self-hosted Gitea instance and
push-mirrored to GitHub. Automation that every repository needs is currently
copied by hand. This project turns this repository into the single, reviewed
collection of reusable Gitea Actions workflows for DevOps professionals and
software engineers. Today it contains one workflow, which copies repository
description and topics from Gitea to the GitHub mirror. The proposal is to
harden that workflow first, document how repositories adopt it, and then add
shared quality-check and release workflows in priority order.

## Methodological and Standards Foundation

Documents follow the SQA and QC framework in `framework/` (use cases after
Larman, *Applying UML and Patterns*). Quality criteria are tagged with
ISO/IEC 25010:2023 characteristics. The domain language is English (IT).

## Problem Statement

- The only workflow exists as three diverging copies (`src/`,
  `.gitea/scoped_workflows/`, and others), and the scoped copy
  currently contains a Python syntax error (`exit 0`).
- There is no automated check of workflow files, so defects such as that one
  are found only when the workflow runs.
- There is no documented way to onboard a repository, set up credentials,
  choose runners or diagnose a failed run.
- Quality checks and release steps are not shared, so each project would
  reinvent them.

## Business Opportunity

A small, versioned, documented workflow collection lets every TirSystem
repository adopt the same secure automation in minutes, and lets a fix be
made once.

## Objectives

- **O1:** Keep the existing metadata sync correct, tested and documented as
  the single implemented capability.
- **O2:** Provide one canonical copy of each workflow with a defined way to
  reach consuming repositories (scoped workflow or copy).
- **O3:** Document and validate credentials, runner labels and failure
  diagnosis for every workflow.
- **O4:** Offer shared quality-check and release workflows, versioned so
  consumers can adopt changes deliberately.
- **O5:** Offer a shared workflow that counts the code files and the lines of
  code (without comment and blank lines) of a repository, reads its coverage
  report and publishes the three results as SVG badges.
- **O6:** Offer shared, versioned actions that bring a VPN (WireGuard or
  Tailscale) up for a deployment job on a Gitea runner, so the job can reach a
  private network.
- **O7:** Offer a shared workflow that checks that the comments in the source
  code of a pull request are written in English, blocks the pull request when
  they are not, and tells its author which comment and why.
- **O8:** Offer a free static security scan, as a scoped workflow, that finds known
  insecure patterns in the source code of a pull request with community rules
  and shows them to its author.
- **O9:** Offer a credential scan, as the first check of the CI pipeline of every
  repository, that stops the pipeline before its other checks run when a change
  adds a token, a password or a key, and tells its author in which file and on
  which line, without printing the value.

## Scope

### In Scope

- Gitea Actions workflows (and GitHub-compatible syntax where it is the same).
- Documentation for DevOps professionals and software engineers.
- A Gitea wiki with the same documentation in English, Danish and Bahasa Malaysia (MIL-005).
- Validation of workflow files and their documentation.
- A shared workflow for code metrics and coverage badges (MIL-010).
- Shared composite actions that connect a deployment job to a private network through WireGuard or Tailscale (MIL-012).
- A shared workflow that checks that comments in source code are in English and tells the author (MIL-013).
- A free static security scan with OpenGrep as a scoped workflow (MIL-016).
- A credential scan that is the first check of the CI pipeline, and the CI and CD of the scoped workflows as two pipelines (MIL-021).

### Out of Scope

- Operating the Gitea instance or runners themselves.
- Application code of consuming repositories.
- Features not backed by an accepted milestone task.
- Behavior that is only proposed: documentation describes implemented
  workflows only; planned ones are marked as planned.

## Expected Benefits

### Tangible Benefits

- One fix reaches all consuming repositories.
- Fewer failed runs caused by missing or over-broad credentials.
- Less time to onboard a repository.

### Intangible Benefits

- Consistent, reviewable automation across TirSystem projects.
- Higher trust in automation that touches credentials.

## Strategic Alignment

Supports TirSystem's practice of a self-hosted primary repository with
public GitHub mirrors, and its SQA framework requirement that code follows
accepted plans.

## Success Criteria

| # | Criterion | Target | Measure |
| --- | --- | --- | --- |
| 1 | Workflow files that fail static validation | 0 on the default branch | Result of the validation task in MIL-001 |
| 2 | Canonical copies per workflow | 1 | Count of files per workflow name |
| 3 | Documented use cases that are implemented or marked planned | 100% | README capability table against workflows present |
| 4 | Repositories consuming a shared workflow | At least 1 besides this one by MIL-002 | Consumer list in README |
| 5 | Repositories that show the code metrics and coverage badges from the shared workflow | At least 1 besides this one by MIL-010 | README of the consuming repository |
| 6 | VPN actions that connect a deployment job on the instance, with no secret in the run log | 2 (WireGuard and Tailscale) by MIL-012 | Recorded runs of MIL-012 tasks 3 to 5 |
| 7 | Comments in source code that are not in English and reach the default branch of a repository that calls the check | 0 after MIL-013 | The check's run on the default branch; a throwaway pull request with a finding that cannot be merged |
| 8 | Findings of the blocking severity that reach the default branch of a repository with scanned source files | 0 after MIL-016 | The scan's run on the default branch; a throwaway pull request with a planted finding that cannot be merged |
| 9 | Credential values that pass the CI of a repository with the credential scan | 0 after MIL-021 | A throwaway pull request with a planted fake credential: the scan is red, the other jobs of the CI are skipped and the finding is named by file and line |

## Risks

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Gitea scoped workflows behave differently from assumption (feature and version not verified) | Onboarding design is wrong | Verify against the actual instance in MIL-002 before documenting it as supported. |
| Token with excess scope is stored in secrets | Compromise of repositories | Document minimum scope; validate token permissions before use. |
| A breaking change reaches consumers unannounced | Consumer pipelines fail | Version and changelog every release (MIL-004). |
| Security-relevant change accepted without security review | Credential or permission defect reaches production | S05 reviews every change to credentials, tokens, permissions and workflow code. |
| The static security scan blocks a pull request on a false positive, or the scan sends source code or usage data out of the instance (O8) | Work is blocked for no reason, or code leaves the organization | No login and no vendor registry (MIL-016 task 2); the licences read before building (task 3); a documented way to silence a finding and a count of false positives in the trial (tasks 6 and 7). |
| The credential scan blocks work on a false positive or on a finding in old history, or it prints a credential into a log (O9) | Work is blocked for no reason, a repository is red on the day of the release, or a leaked credential is copied into a log | The scan reads only what a change adds, and a baseline file of the repository holds accepted findings; every value is redacted in the output (MIL-021 task 5); a report-only scan of every repository counts the findings before the scan fails anything (task 6). |

## Assumptions

- The Gitea instance has Actions enabled and an `ubuntu-latest` runner with `python3`.
- A mirrored repository has at most one GitHub push mirror. Repositories without a GitHub mirror are skipped successfully.
- S01 (Product Owner) and S05 (DevOps owner and security authority) are both maintainers.
- For the VPN actions (MIL-012), S03 provides a runner whose container has the capability `NET_ADMIN` and the device `/dev/net/tun`, and the test peers; the actions do not configure the runner.
- For the English-comments check (MIL-013), S03 provides a Gitea token that may comment on pull requests, as an organization secret, and S01 or S03 decide which repositories mark the check as required; the workflow does not change branch protection.
- For the security scan (MIL-016), the runner is Linux x86_64 and can reach `github.com` (the OpenGrep release and its rules); MIL-016 task 2 verifies it before anything is built.
- For the credential scan (MIL-021), the runner is Linux x86_64, and the scan tool is a pinned release of an open-source binary that is fetched once and checked against a known checksum; the action built for GitHub is not used.

## Constraints

- Workflows use only tools available on the runner; the current workflow uses the Python standard library only.
- Secrets are supplied as repository or organization secrets, never committed.
- A VPN key or token never appears in a log, an artifact or a command line (MIL-012).
- The English-comments check (MIL-013) runs without sending source text to a service outside the instance, and its token never appears in a log.
- The security scan (MIL-016) runs without a login and does not send source code to a service outside the instance; MIL-016 task 2 verifies it, and the licences of the engine and the rules are read from their sources before the scan is built (MIL-016 task 3).
- The credential scan (MIL-021) runs without a login, a licence key or a GitHub token, does not send a change to a service outside the instance, and never prints, passes on a command line or stores a credential value it finds.
- Nothing is written under `src/` or `tests/` before the matching milestone is accepted.

## Cost–Benefit Assessment

| Costs | Benefits |
| --- | --- |
| Maintainer time for planning, documentation and tests (qualitative; no external cost) | Avoided duplication and fewer credential and configuration failures across repositories |

## Stakeholders

| Stakeholder ID (SA) | Interest in this project |
| --- | --- |
| S01 | Owns scope, accepts the documents and co-maintains the workflows |
| S02 | Consumes shared workflows |
| S03 | Operates runners and secrets |
| S05 | Co-maintains the workflows and reviews their security |
| S04 | Sees mirror metadata |

## Recommendation

Proceed — the first milestone fixes a known defect in the only existing workflow and the later ones add value only after it is accepted.

---

[SA-001]: ./stakeholder-analysis.md
[d4901e0]: https://git.tirsystem.com/TirSystem/git-workflows/commit/d4901e026d9fdf0c3a9fb86f46a59bf1f73dc53b
[ec840da]: https://git.tirsystem.com/TirSystem/git-workflows/commit/ec840daffe7205cc22ebcf36189fdac88e642567
