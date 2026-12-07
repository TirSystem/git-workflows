# Every published wiki has the framework footer

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-027 |
| CrossReference | [BC-001], [US-001], [MIL-014], [MIL-021], [ADR-0013], [ADR-0014], [ADR-0019] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-07 | Deprecated | Jens Tirsvad Nielsen | S01 | Criterion 4: the existing tests change only their expected pages and counts, because the footer is a new page (S01 decided in chat) | [ca57e3e] |
| 2026-12-07 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Evidence of task 5: release 4.17.0 and the footer read back on the wiki of `repo-foundry` and of this repository; Go in RC-168 | [a783e3c] |

---

## Purpose

Decide how every wiki that the job `publish-wiki` of the scoped `CD` (`.gitea/scoped_workflows/cd.yml`)
publishes gets the same footer, which S01 asked for in chat on 2026-12-04:

```markdown
---

<p align="center">
  <sub>Created with the <a href="https://git.tirsystem.com/TirSystem/sqa-qc-framework">SQA and QC Framework</a> by TirSystem • <a href="https://git.tirsystem.com/TirSystem/sqa-qc-checklists">Repository on Gitea</a></sub>
</p>
```

Gitea shows the page `_Footer` of a wiki below every page, as it shows `_Sidebar` beside it
([ADR-0014]). The job publishes the Markdown files of `docs/wiki/` ([ADR-0013]); this repository's
`docs/wiki/` has no `_Footer.md`, so its wiki has no footer.

Two questions were S01's to decide; S01 accepted both recommendations in chat on 2026-12-04:

1. **Who gets the footer.** A job of `cd.yml` runs in every repository of the organisation, so a change
   to `tools/publish_wiki.py` changes every wiki at its next publish ([ADR-0019]). Recommendation:
   `tools/publish_wiki.py` publishes the footer as the page `_Footer` when `docs/wiki/` has no
   `_Footer.md`; a repository that has its own `_Footer.md` keeps it. The footer is then one text in
   one place, and no repository has to copy it.
2. **The second link.** The text links "Repository on Gitea" to `TirSystem/sqa-qc-checklists`, not to
   the repository whose wiki it is. Recommendation: keep the text exactly as given; a link to the
   repository of the wiki would differ per repository and is a later change if S01 wants it.

Decided (S01, 2026-12-04): every repository without its own `_Footer.md` gets the default footer,
and the text is used exactly as given.

## Deliverable

- The decision, recorded as an amendment of [ADR-0013]: the default page `_Footer`, its text, and that a
  repository's own `_Footer.md` wins.
- `tools/publish_wiki.py` publishing the footer when the folder has none, with offline tests.
- The README, `guides/adoption-rules.md` (the wiki row), the wiki pages in three languages and the
  changelog entry under Added.
- A minor release, and the footer read back on the wikis of this repository and of one other.

Not in this milestone: a footer per page written into the Markdown of each page, a different text per
repository, a change to `build_wiki.py` or to the pages of `docs/wiki/`, and a change to `WIKI_PRUNE`.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | Gitea shows the page `_Footer` below every page of a wiki, and its HTML (`<p align="center">`, `<sub>`, the two links) is kept by the instance's sanitiser | Found out on the wiki of the scratch repository with a page written by hand and removed again; the rendered page is described here, dated | Assumed, or the footer is shown without its centring or its links |
| 2 | A repository without `_Footer.md` gets the page `_Footer` with the text of the Purpose, byte for byte; a repository with its own `_Footer.md` keeps it | Offline tests for both cases | The text differs, or a repository's own footer is overwritten |
| 3 | A publish where the wiki already has the default footer changes nothing; the page counts in the log include the footer | An offline test of a second run, and the log of a run read back | A second run updates `_Footer`, or the counts are wrong |
| 4 | Every other behaviour of `tools/publish_wiki.py` is unchanged: no secret is printed, an empty folder still publishes nothing and deletes nothing, `WIKI_PRUNE` still decides about other pages | The existing offline tests pass; the only changes to them are the page `_Footer` in their expected pages and page counts | An old test changed in anything else |
| 5 | The README, `guides/adoption-rules.md`, the wiki pages in three languages and the changelog describe the footer and how a repository replaces it | `python tools/build_wiki.py --check` is clean and `CI` is green | A document contradicts the behaviour, or a check fails |
| 6 | The change is released by merging the changelog as a minor version, and the footer is shown on the wiki of this repository and of `TirSystem/repo-foundry` after their next publish (a push that changes `docs/wiki/`, or a run of `CD` started by hand, which runs every job) | The tag, the release page and the major tag `v4` are read back through the API, and both wikis show the footer | A release made by hand, `v4` not moved, or a wiki without the footer |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-014] | The scoped publishing of `docs/wiki/` and `tools/publish_wiki.py` with its tests |
| [MIL-021], release 4.0.0 (delivered 2026-11-22) | The job `publish-wiki` of `cd.yml`, which fetches the script at `v4` |
| [ADR-0014] | The special page `_Sidebar`, the model for `_Footer` |
| S01 | Decided questions 1 and 2 (2026-12-04), provides the scratch wiki for criterion 1 and merges the changelog entry |

## Traceability

| Business Case objective / KPI / user story | Reference |
| --- | --- |
| O2 (one canonical copy of each workflow, used the same way by every repository) | [BC-001] |
| User stories | [US-001] (no new story: the tasks are technical; the footer is seen by the readers of every wiki) |

## Ownership

| Role | Stakeholder ID (SA) |
| --- | --- |
| Owner | S05 |
| Approving reviewer | S01 |

## Target Date

2026-12-11 — proposed by the author, seven days from 2026-12-04; the Business Case sets no deadline and
the date is inside the plan window, whose last decision is 2026-12-26 ([PP-001]); accepted by S01 in chat on 2026-12-04.

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Find out how Gitea shows a wiki footer | On the wiki of the scratch repository, write the page `_Footer` by hand with the text of the Purpose, read a page back and record whether the footer is shown below it with its centring and both links, then remove the page (criterion 1). Needs S01 for the scratch wiki. | No | |
| 2 | Decide and record | With the result of task 1 and S01's decisions on questions 1 and 2, write the amendment of [ADR-0013]: the default `_Footer`, its text and that a repository's own `_Footer.md` wins. Review it and wait for S01 to accept it before the script changes. | No | |
| 3 | Publish the footer from the script | In `tools/publish_wiki.py`, add the page `_Footer` with the text of the Purpose when the folder has no `_Footer.md`, before the pages are compared, so a second run is a no-op. Offline tests for criteria 2 to 4; the existing tests unchanged. | No | |
| 4 | Describe it | The README, `guides/adoption-rules.md` (the wiki row), the wiki pages in three languages, the project plan row and the changelog entry under Added (criterion 5). | No | |
| 5 | Release a minor version and read the wikis back | Merging the changelog entry releases it; read the tag, the release page and `v4` back, and the footer on the wikis of this repository and of `TirSystem/repo-foundry` after their next publish; where no wiki change is due, start `CD` by hand (criterion 6). | No | |

## Evidence of task 1

Read on 2026-12-07 on the wiki of the private scratch repository `TirSystem/ci-readback-scratch`
(Gitea 28.3.0), signed in with S01's browser session.

| Fact | What the read showed |
| --- | --- |
| The pages | `Home`, `Second` and `_Footer` with the text of the Purpose, written through the API |
| Where the footer is shown | Below the content of both `Home` and `Second`, in its own box |
| The HTML | `<p align="center">` is kept and the text is centred, `<sub>` is kept, both links are kept with their targets; the sanitiser adds `rel="nofollow"` |
| The line above | The `---` of the text is drawn as a rule inside the footer box |
| Afterwards | All three pages were deleted; the wiki lists no page |

## Evidence of task 5

Read on 2026-12-07, after release 4.17.0.

| Fact | What the read showed |
| --- | --- |
| The release | CD made `v4.17.0` and its release page from the merged changelog and moved `v4`; `v4.17.0`, `v4` and `main` are the commit `e97e7e3` |
| `repo-foundry`, first publish | `CD` started by hand (run 521): `Published 15 page(s) ... 1 created, 0 updated, 0 deleted`; the new page is `_Footer` |
| `repo-foundry`, the wiki | `Home` shows the footer below the page, centred, with both links and their targets |
| `repo-foundry`, second publish | `CD` started by hand again (run 522): `Published 15 page(s) ... 0 created, 0 updated, 0 deleted` |
| `git-workflows`, run by hand on the released commit | Run 1764 stopped in `wait-for-ci`: the tags `v4.17.0` and `v4` made Gitea post `skipped` statuses `CI / ... (push)` on the same commit, over the green ones. The publish needs a newer commit on `main` |
| `git-workflows`, publish | `CD` started by hand on the next commit of `main` (run 1770): `Published 44 page(s) ... 1 created, 0 updated, 0 deleted`. The first attempt of the job did not start (Docker on the PC runner had no free network range) and was run again |
| `git-workflows`, the wiki | `Home` shows the footer below the page, centred, with both links and their targets |

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[PP-001]: ../project-plan.md
[MIL-014]: ./mil-014-wiki-publishing-scoped-again.md
[MIL-021]: ./mil-021-ci-and-cd-scoped-workflows.md
[ADR-0013]: ../adr/adr-0013-wiki-publishing-scoped-workflow.md
[ADR-0014]: ../adr/adr-0014-wiki-sidebar-and-language-page-names.md
[ADR-0019]: ../adr/adr-0019-ci-and-cd-scoped-workflows.md
[ca57e3e]: https://git.tirsystem.com/TirSystem/git-workflows/commit/ca57e3e3289c2e9eeb14e4a59722f36c7bfa4ce8
[a783e3c]: https://git.tirsystem.com/TirSystem/git-workflows/commit/a783e3c624e721a6a54cb9c1f761bc90b15aa162
