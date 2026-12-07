# Review Record: the release and the read-back of the wiki footer (MIL-027 task 5)

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-168 |
| CrossReference | [MIL-027], [QC-MIL-001] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-07 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Initial version; verdict Go on the Evidence of task 5 of MIL-027 | [abbd421] |

---

## Artifact Under Review

- Instance reviewed: the Evidence of task 5 of [MIL-027]
- Checklist used: [QC-MIL-001]
- Scope: delta review of the Go / No-Go criteria 3 and 6
- Language and domain: n/a (technical type)
- Language reviewer: none
- Mode: autonomous, not independent (the agent made the release and read it back; the AI reviewed it as stand-in for S01)
- Review date: 2026-12-07

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| MIL 3 | A second publish changes nothing, and the page counts include the footer | Pass | Run 522 of `repo-foundry`: 15 pages, 0 created, 0 updated, 0 deleted. The offline test of a second run is in the suite. |
| MIL 6 | Released as a minor version by the changelog, `v4` moved, and both wikis show the footer | Pass | 4.17.0, made by CD; the footer was read on the `Home` page of both wikis. |

## Overall Verdict

Go. Criteria 3 and 6 are met. The review is not independent.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Make `wait-for-ci` and the release validation read the CI result of a commit that the release tags have marked `skipped` (S01 asked for it in chat on 2026-12-07; planned as a milestone of its own) | S05 | 2026-12-18 |
| Remove the Docker networks left on the PC runner by interrupted jobs, which stopped `publish-wiki` and `sync-metadata` from starting | S01 | 2026-12-11 |

---

[MIL-027]: ../../milestones/mil-027-wiki-footer.md
[QC-MIL-001]: ../../../framework/qc/artifacts/qc-milestones-gateways.md
[abbd421]: https://git.tirsystem.com/TirSystem/git-workflows/commit/abbd421153bcc32090e4dc2e4a441d2da7492aad
