# ADR-0013: Wiki publishing as a scoped workflow

## Metadata
| Key | Value |
| --- | --- |
| ID | ADR-0013 |
| CrossReference | [MIL-014], [MIL-027], [ADR-0009], [ADR-0004], [ADR-0014], [ADR-0019] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-11-23 | Deprecated | Jens Tirsvad Nielsen | S01 | Pointer row (RC-117 action): ADR-0019 replaces the file layout of this decision: the workflow file `publish-wiki-pages.yml` is replaced by the job `publish-wiki` of the scoped `cd.yml`; the folder `docs/wiki/` as the opt-in, the script and the token stand | [43cc2f5] |
| 2026-12-07 | Accepted | Jens Tirsvad Nielsen | S01 | Amendment (MIL-027 task 2): the job publishes a default page `_Footer` where `docs/wiki/` has none; a repository's own `_Footer.md` wins; accepted by S01 in chat on 2026-12-07; Go in RC-167 | [bc9d5a4] |

Allowed Status values: `Proposed`, `Accepted`, `Rejected`, `Deprecated`, `Superseded by ADR-NNNN`.

---

## Context

[ADR-0004] published wikis with a scoped workflow and a marker file
`wiki/.publish`. [ADR-0009] replaced it with the reusable workflow
`publish-wiki-pages.yml`, because the marker was an opt-in the workflow had to
guard, and a repository needed to say where its wiki is. Since then the folder
is settled: the framework prescribes the wiki in `docs/wiki/`, and every
publishing repository uses the defaults. Seven repositories carry a caller file
with the same trigger and the same secret, and the only setting a caller adds
to the defaults is `prune`; each caller is a file to keep current when the
workflow changes.

Options:

1. **Keep the reusable workflow.** Explicit opt-in per repository, but a caller
   file per repository that repeats the same trigger and the same secret.
2. **A scoped workflow that runs in every repository and publishes when
   `docs/wiki/` exists.** Nothing to copy or call; the opt-in is the folder
   itself, which is also what the content is.
3. **A scoped workflow with a marker file.** The marker was the thing
   [ADR-0009] removed; the folder says the same thing.

## Decision

Wiki publishing is the scoped workflow `.gitea/scoped_workflows/publish-wiki-pages.yml`,
which runs in every repository and publishes `docs/wiki/` when the folder
exists; the reusable workflow, its inputs and the caller files are removed.

The rules that follow from it:

- The settings are fixed, not inputs: the folder is `docs/wiki`, pruning is off,
  and the script is fetched from this repository at the current major tag.
- The secret `TOKEN_FOR_GITEA_WIKI` is read from the organization secrets of the
  running repository; there is no fallback to another token.
- The workflow runs on a push to `main` that changes `docs/wiki/**`, and
  manually, and ends without doing anything when the folder does not exist.
- Pages that are in the wiki but not in the folder are kept, so a repository
  that needs pruning removes them by hand.
- The script, the page-title rules, the empty-folder protection and the error
  categories of [ADR-0004] and [ADR-0003] are unchanged.

### Amendment (2026-12-07, MIL-027): the default footer

S01 asked in chat on 2026-12-04 for the same footer on every published wiki. Gitea shows the page
`_Footer` below every page of a wiki, as it shows `_Sidebar` beside it ([ADR-0014]); read back on this
instance on 2026-12-07 (Evidence of task 1 of [MIL-027]).

- `tools/publish_wiki.py` publishes the page `_Footer` with the text below, byte for byte, when
  `docs/wiki/` has no `_Footer.md`.
- A repository that has its own `docs/wiki/_Footer.md` keeps it; the default is never written over it.
- The default is added before the pages are compared, so a publish where the wiki already has it
  changes nothing, and the page counts of the log include it.
- The text lives in one place, the script. No repository copies it.

```markdown
---

<p align="center">
  <sub>Created with the <a href="https://git.tirsystem.com/TirSystem/sqa-qc-framework">SQA and QC Framework</a> by TirSystem • <a href="https://git.tirsystem.com/TirSystem/sqa-qc-checklists">Repository on Gitea</a></sub>
</p>
```

Options not taken: a `_Footer.md` copied into every repository (one text in many places), and a footer
written into every page (it changes the content of the pages and their translations).

## Consequences

**Positive:**

- Nothing to add to a repository: a folder `docs/wiki/` is the whole opt-in, and
  there is one workflow to maintain instead of one plus seven callers.
- A change to the workflow reaches every repository at once, the way the
  metadata sync does.

**Negative:**

- Security: every repository of an organization that has `docs/wiki/` can write
  its own wiki with the organization token. A repository that must not publish
  has to disable its wiki or not use the folder; before the release a scan names
  the repositories that would start publishing (`027-sandbox` and `028-pomodoro`
  did not in MIL-009).
- A repository cannot choose another folder or prune; the repositories whose
  caller sets `prune: "true"` lose that, and a page deleted from `docs/wiki/`
  then stays in the wiki. One that needs either stays on `@v2` of the reusable
  workflow, which keeps working because the `v2` tag is not moved.
- Removing the reusable workflow is a breaking change under [ADR-0006]: release
  3.0.0. A repository that keeps its caller at `@v3` fails and one that keeps
  both publishes twice, so the callers are removed first (MIL-014 task 5).
- A scoped workflow cannot be pinned by a repository and follows the major tag
  of the script; a faulty script release reaches all repositories until the tag
  is moved back.
- Amendment: every wiki of the organisation gets the footer at its next publish, whether the
  repository asked for it or not; one that wants none or another adds its own `_Footer.md`. The second
  link of the text goes to `TirSystem/sqa-qc-checklists`, not to the repository of the wiki, as S01
  decided on 2026-12-04.
- It reverses a decision reached two weeks earlier ([ADR-0009]) and the
  framework template `templates/ci/publish-wiki.yml` is retired with it.

## Affected Artifacts

- [MIL-014] — the plan this decision belongs to.
- [ADR-0009] — its delivery and caller parts are replaced; its token rule and
  the amendment of the `tools-ref` default stand as history for `@v2`.
- [ADR-0004] — its token and safety rules stand; its marker is not restored.
- [ADR-0019] — replaces the file layout of this decision; what stays is listed in its Decision.
- [MIL-027] — the plan of the amendment.
- [ADR-0014] — the model of the special page.

---

[MIL-014]: ../milestones/mil-014-wiki-publishing-scoped-again.md
[ADR-0003]: ./adr-0003-wiki-publish-token.md
[ADR-0004]: ./adr-0004-shared-wiki-publishing-opt-in.md
[ADR-0006]: ./adr-0006-release-process-and-version-pinning.md
[ADR-0009]: ./adr-0009-wiki-publishing-reusable-workflow.md
[ADR-0019]: ./adr-0019-ci-and-cd-scoped-workflows.md
[43cc2f5]: https://git.tirsystem.com/TirSystem/git-workflows/commit/43cc2f5e4b24d3252eaccb6741e43484826531a3
[MIL-027]: ../milestones/mil-027-wiki-footer.md
[ADR-0014]: ./adr-0014-wiki-sidebar-and-language-page-names.md
[bc9d5a4]: https://git.tirsystem.com/TirSystem/git-workflows/commit/bc9d5a45de7af6d4d1869bb009ca02322b74266e
