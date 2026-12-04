<!-- Generated from guides/upgrading.md by tools/build_wiki.py. Edit the source, not this page. -->

> This page is generated from [`guides/upgrading.md`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/guides/upgrading.md). Changes made here are overwritten the next time the wiki is published.

**English** · [Dansk](Upgrading-da) · [Bahasa Melayu](Upgrading-ms)

# Upgrading to a new version of the shared workflows

How a software engineer adopts a new release of the shared workflows safely:
read the changelog, try the update in one place, and go back if it fails. The
version rules are those of the release process: one version for the whole
repository, tags `vMAJOR.MINOR.PATCH` and a moving major tag `vMAJOR`.

## Which version you follow

| In your `uses:` line | You receive | When to use it |
| --- | --- | --- |
| `@v1.2.0` | nothing new, ever | a pipeline that must not change |
| `@v1` | compatible releases only (minor and patch) | the default for a project |
| `@main` | everything, unreleased | never; only for this repository's own tests |

A breaking release gets a new major version (`v2`), so a pipeline on `@v1`
never receives it until you change the line yourself.

The current major is `v4`; `v3` is still supported. `v1` and `v2` are
unsupported from 2026-12-04: their tags stay, so a pipeline pinned to them still
runs, but they get no fix, security fixes included. Move such a pipeline to
`@v4` with the steps below.

The quality-checks workflows (`quality-checks.yml`, `quality-checks-cpp.yml` and
`quality-checks-csharp.yml`) and the code-metrics workflow (`code-metrics.yml`)
fetch their scripts at their input `tools-ref`, which defaults to the current major tag (`v4`). To pin one completely, call it at an exact tag and set
`tools-ref` to the same tag; otherwise the script follows the major tag.

The scoped workflows **CI** (`ci.yml`) and **CD** (`cd.yml`) are delivered by the
instance and are not in your `uses:` lines; you cannot pin them, but they fetch
their scripts at the major tag. `CD` publishes `docs/wiki/` (job `publish-wiki`)
and the mirror metadata (job `sync-metadata`) on its own. A repository that
called `publish-wiki-pages.yml` with `uses:` no longer needs the call: remove the
caller workflow. The wiki publish does not delete pages that are not in the
folder.

## Required checks: from the six scoped workflows to `CI` and `CD`

Release 4.0.0 replaces the six scoped workflows by `ci.yml` (`CI`) and `cd.yml` (`CD`) ([ADR-0019](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/docs/adr/adr-0019-ci-and-cd-scoped-workflows.md)).
A branch rule that requires a check by its old name would wait for a check that no longer runs, so
the names change:

| Old required check | New required check | Notes |
| --- | --- | --- |
| `TirSystem/git-workflows: Validate / *` | `TirSystem/git-workflows: CI / validate (pull_request)` | Same validation, same opt-in. |
| `TirSystem/git-workflows: OpenGrep / *` | `TirSystem/git-workflows: CI / opengrep (pull_request)` | Same scan, same opt-in. |
| `TirSystem/git-workflows: Release / *` | `TirSystem/git-workflows: CI / release-check (pull_request)` | The pull request check of the changelog; the release itself moved to `CD / release (push)`, which is not required. |
| (new) | `TirSystem/git-workflows: CI / secret-scan (pull_request)` | The credential scan, first in the run; it skips the three jobs above when it finds a credential. |
| `TirSystem/git-workflows: Publish wiki / *`, `Sync GitHub mirror metadata / *`, `Publish accepted milestones / *` | `CD / publish-wiki`, `CD / sync-metadata`, `CD / sync-milestones` | Never required; they run on a push, so nothing to change. |

A rule that requires `TirSystem/git-workflows: *` needs no change: every status that matches must
be green, old and new alike. A rule with status checks switched off needs none either.

`tools/migrate_required_checks.py` changes the rules that name the old checks. It needs
`TOKEN_FOR_GITEA_REPO` (the token must be allowed to change branch rules) and does nothing unless
you pass `--apply`. Use the two phases in this order:

1. **Now, while both sets of workflows run:** `python tools/migrate_required_checks.py add`
   shows the plan; add `--apply` to put the new names next to the old ones. Nothing then requires a
   check that cannot run.
2. **After 4.0.0 has removed the six old files:** `python tools/migrate_required_checks.py remove`
   shows the plan; add `--apply` to drop the old names. One change per rule, so a rule never has
   fewer checks than it needs.

Limit a run with `--repo owner/name` or `--owner name` (both can be repeated). Archived
repositories are skipped. After each change the rule is read back and compared; a failure in one
repository is reported and the others go on, and the exit code is 1 if anything failed.

## Reading a changelog entry

Open `CHANGELOG.md` of `TirSystem/git-workflows`, or the release page of the tag.
An entry has up to four groups:

| Group | What it means for you |
| --- | --- |
| Breaking | You must act: a name, an input, a secret or a default changed. A release with this group has a new major version |
| Added | Nothing to do; a new optional input, workflow or capability |
| Changed | Nothing to do; no visible effect for existing callers |
| Fixed | Nothing to do; a fix you receive on `@v1` |

An entry that changes credentials, tokens or permissions says so; check your
secrets before you upgrade.

## Trying an update

1. Change the version in **one** repository, on a branch:
   ```yaml
   jobs:
     quality:
       uses: TirSystem/git-workflows/.gitea/workflows/quality-checks.yml@v2
   ```
2. Open a pull request and read the run. A failing check shows the tool, the
   file and the message (see the guide for reading quality-check results).
3. For a breaking release, follow the upgrade notes of the changelog entry,
   then repeat.
4. When the pull request is green, make the same change in the other
   repositories.

## Going back

1. Change the line back to the previous exact tag, for example `@v1.2.0`, and
   merge it. Exact tags are never deleted or moved, so this always works.
2. Tell the maintainers which release failed and what you saw, so that the
   major tag can be moved back and a fix released.

## When something is unclear

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| The run says the workflow cannot be found | The tag does not exist, or the path is wrong | Check the tag on the release page and the path `.gitea/workflows/quality-checks.yml` |
| A green pipeline turned red after a release on `@v1` | A compatible release should not do this | Pin the previous exact tag and report it as a defect |
| An input is no longer accepted | A breaking release renamed it | Read the Breaking group of the entry |
