# UC-001: Synchronize Repository Metadata

## Metadata
| Key | Value |
| --- | --- |
| ID | UC-001 |
| CrossReference | [UCD-001], [US-001], [SA-001], [MIL-023] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-10-10 | Deprecated | Jens Tirsvad Nielsen | S01 | Initial version | [a2bf2d4] |
| 2026-11-27 | Accepted | Jens Tirsvad Nielsen | S01 | The schedule does not start the workflow; a description outside the length search engines accept is reported (MIL-023); accepted by S01 in chat on 2026-11-27 | [52383ec] |

---

**Format:** Brief

**Title:** Synchronize Repository Metadata
**Scope:** Reusable Workflow Collection
**Level:** user-goal
**Primary Actor:** DevOps Professional
**Stakeholders:** S05, S04 (interests below)
**Stories:** US-001.01, US-001.02, US-001.27

## Brief

A push to `main` or a manual run starts the workflow. It checks that both tokens are accepted and that the GitHub token can administer the mirror, reads the description and topics from Gitea, finds the single GitHub push mirror, and sets the description and replaces the topics on GitHub. A description too short or too long for search engines is reported with the allowed range and copied all the same. The run ends with a line that names the repository it synchronized.

**Stakeholder interests**

- S05 — the mirror shows what the primary repository shows, with no manual copying
- S04 — the description and topics on the mirror are correct and current

**Preconditions:** The repository has Actions enabled and a runner, both secrets are stored, and at most one GitHub push mirror is configured.

**Postconditions (success guarantee):** The description and topics of the GitHub mirror equal those of the Gitea repository, or the run ended without a change and said why.

---

[UCD-001]: ../../use-case-diagram.md
[US-001]: ../../user-stories.md
[SA-001]: ../../stakeholder-analysis.md
[MIL-023]: ../../milestones/mil-023-repository-description-length.md
[a2bf2d4]: https://git.tirsystem.com/TirSystem/github-action/commit/a2bf2d420416f7aff2badc6fe32a7690e2e523fd
[52383ec]: https://git.tirsystem.com/TirSystem/git-workflows/commit/52383ec582210d22fcb5de4519b8502033065ad0
