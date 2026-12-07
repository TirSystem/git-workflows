<!-- Generated from guides/onboarding.md by tools/build_wiki.py. Edit the source, not this page. -->

> This page is generated from [`guides/onboarding.md`](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/guides/onboarding.md). Changes made here are overwritten the next time the wiki is published.

**English** · [Dansk](Onboarding-da) · [Bahasa Melayu](Onboarding-ms)

# Onboarding a repository

How a DevOps professional makes a TirSystem repository use the shared
metadata sync, the job `sync-metadata` of the scoped workflow `CD`, and which runners it needs.
This guide covers that job; the other jobs of `CD` and the scoped workflow `CI`
have their own guides.

## What has been verified

| Item | Status |
| --- | --- |
| Gitea version | 1.27.3 |
| The metadata sync runs in this repository as a scoped workflow | Verified with the earlier workflow `sync-github-metadata.yml`: run 16, `workflow_dispatch`, succeeded. That file is replaced by the job `sync-metadata` of `.gitea/scoped_workflows/cd.yml` (ADR-0019); this table does not record a run of the new job. |
| The same workflow applies to other repositories automatically | Verified with the earlier workflow on 2026-10-10: it ran, with no copy in the repository, in repositories of `TirSystem`, `TirSystem-BashScript`, `vl-staal` and `Tirsvad-Udemy-100-days-of-code` (for example `TirSystem/sqa-qc-checklists` and `TirSystem-BashScript/RepoFoundry`). The script it ran changed when this repository's changed. |

Delivery is automatic, so a repository needs no copy of the workflow. Secrets are not shared between organisations: each organisation needs its own (step 3).

## Steps

1. **Check the prerequisites** in the repository: Actions are enabled, and a
   runner with the label `ubuntu-latest` and `python3` is online (see
   [Runners](#runners)).
2. **Configure one GitHub push mirror** in the repository settings
   (Settings, Repository, Mirror settings, Push mirror). The workflow fails
   when there are several GitHub mirrors. With none, it succeeds without
   syncing anything.
3. **Add the two secrets** in the repository (or organization) settings,
   using the scopes in [credentials.md](Credentials). The workflow runs in
   every repository of an organization, so store the secrets once per
   organization; a repository in another organization does not see them:
   - `TOKEN_FOR_GITEA_REPO`
   - `TOKEN_FOR_GITHUB_REPO` (the GitHub token only)
4. **Deliver the workflow:** scoped workflows apply to every repository on
   this instance, so there is nothing to copy. Only where scoped delivery is
   not set up, copy `.gitea/scoped_workflows/cd.yml` (the job `sync-metadata` is
   part of it) from `TirSystem/git-workflows` to `.gitea/workflows/` in the
   target repository, pin the copy to a reviewed version and re-copy when it
   changes.
5. **Set a description and topics** on the Gitea repository, so there is
   something to sync. The description is at least 21 characters and at most the
   smaller of `157 - len(name)` and `146 - len(owner/name)`, where `owner/name`
   is that of the GitHub mirror: search engines flag a page whose meta
   description is not 25 to 160 characters, and each host adds the repository
   name to it ([why](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/guides/repository-settings.md#1-repository-settings)).
6. **Run it once manually:** Actions, **CD**, Run workflow. A manual start
   runs every job of `CD`; the milestone sync is a dry run unless the input
   `dry_run` is set to false. The log of the job `sync-metadata` must end with
   `Synced description and topics to <owner>/<repo>.` and the GitHub repository
   must show the same description and topics. A line
   `::warning::[description]` means that the description is outside the length of
   step 5; the run stays green.
7. If it fails, use [troubleshooting.md](Troubleshooting).

## When an edit reaches GitHub

Editing the description or the topics on Gitea starts no run. The GitHub mirror
keeps the old text until the job `sync-metadata` runs again:

| What happens | Copies the edit |
| --- | --- |
| A push to `main` | Yes |
| A manual start: Actions, **CD**, Run workflow | Yes; use this right after an edit |
| The daily schedule (03:17 UTC) that `cd.yml` declares | No: Gitea does not support `schedule` in a scoped workflow |

The job waits for the `CI` of the commit it runs on. A red `CI` status, or one
still pending when the wait ends, stops the run and nothing is copied, so fix
`CI` first.

## Publish a wiki (optional)

The job `publish-wiki` of the scoped workflow `CD` copies the Markdown pages in
`docs/wiki/` to the repository wiki when a change to `docs/wiki/` is merged to
`main`. It is delivered by the instance to every repository, so there is nothing
to call or copy; a repository without a `docs/wiki/` folder is skipped. Pages
that are in the wiki but not in the folder are kept.
A folder without `_Footer.md` gets a default page `_Footer`, which Gitea shows below every wiki page
and which links the SQA and QC Framework. To replace it, add your own `docs/wiki/_Footer.md`; a footer
written by hand in the wiki is replaced at the next publish, so keep yours in the folder.
The wiki has English and the product owner's language as a minimum.

1. Enable the wiki in the repository settings.
2. Add Markdown pages to `docs/wiki/`. The file name is the page name: `Home.md`
   is the home page. A hyphen in the name is a space in the page name:
   `Home-da.md` is the page "Home da", and a link to it is `[Dansk](https://git.tirsystem.com/TirSystem/git-workflows/src/branch/main/guides/Home-da)`.
3. Store `TOKEN_FOR_GITEA_WIKI` as a secret of the repository's organization,
   using the scope in [credentials.md](Credentials).
4. Merge the change to `main`. The log must end with `Published <n> page(s) to
   the wiki of <owner>/<repo>`.

## Runners

| Item | Value |
| --- | --- |
| Label the workflows use | `ubuntu-latest` |
| Labels offered by the runner on this instance | `ubuntu-latest`, `ubuntu-24.04`, `ubuntu-22.04` |
| Tools the job `sync-metadata` needs | `python3` (standard library only), outbound HTTPS to the Gitea API and `api.github.com` |
| Needed for `actions/checkout` (used by the `CI` and `CD` workflows) | `git` and Node.js, normally in the runner image |

**Check that a suitable runner is online** (needs permission to view runners):

```bash
curl -s -H "Authorization: token $TOKEN_FOR_GITEA_REPO" \
  https://git.tirsystem.com/api/v1/repos/<owner>/<repo>/actions/runners
```

For runners shared by the whole instance, an administrator uses
`/api/v1/admin/actions/runners`. At the time of writing the repository and
organization lists are empty and one instance-level runner (`36cd20104923`)
is `online`.

**Offline or incompatible runner**

| Symptom | Likely cause | Action |
| --- | --- | --- |
| Run stays `waiting` | No online runner has the label in `runs-on` | Start the runner, or register one with the label |
| Job fails at the start with a missing command | Runner image lacks `python3`, `git` or Node.js | Use an image that has them |
| Job cannot reach the API | Runner has no outbound HTTPS | Fix runner network or proxy settings |
