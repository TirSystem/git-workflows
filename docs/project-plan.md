# Project Plan: TirSystem Reusable Workflows

## Metadata
| Key | Value |
| --- | --- |
| ID | PP-001 |
| CrossReference | [BC-001], [SA-001], [ADR-0002], [US-001], [MIL-001], [MIL-002], [MIL-003], [MIL-004], [MIL-005], [MIL-006], [MIL-007], [MIL-008], [MIL-009], [MIL-010], [MIL-011], [MIL-012], [MIL-013], [MIL-014], [MIL-015], [MIL-016], [MIL-017], [MIL-018], [MIL-019], [MIL-020], [MIL-021], [MIL-022], [MIL-023], [MIL-024], [MIL-025], [MIL-026], [MIL-027], [MIL-028], [MIL-029], [MIL-030], [MIL-031], [MIL-032], [MIL-033], [MIL-034], [MIL-035], [MIL-036], [MIL-038], [RC-105], [RC-112], [RC-108], [RC-096], [RC-090], [RC-118], [RC-125], [RC-128], [MIL-037], [MIL-039], [MIL-040], [MIL-041], [MIL-042], [MIL-043], [MIL-044], [MIL-045], [MIL-046], [MIL-047] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-21 | Deprecated | Jens Tirsvad Nielsen | S01 | MIL-046 added: the SBOM of a C# repository holds only what it ships; accepted by S01 in chat on 2026-12-21, Go in RC-200 | [8c8683a] |
| 2027-01-01 | Accepted | Jens Tirsvad Nielsen | S01 | MIL-047 added: the SBOM of a C# repository names the product; accepted by S01 in chat, Go in RC-204 | [ce69ebb] |

---

## Purpose

This plan schedules twenty-four milestones that move the repository from one
workflow with known defects to a documented, versioned collection of shared
workflows. The Business Case sets no deadline, so the dates are the plan's own; they were confirmed on 2026-10-10 by S01, standing in for S05 (ADR-0002).

## Planning Assumptions

- Week 1 starts 2026-10-05; phases are two weeks long; the last decision is 2026-12-26; MIL-007 follows in January 2027 (2027-01-04 to 2027-01-16, confirmed on 2026-10-11 by S01), and MIL-047 has its decision on 2027-01-08 (accepted by S01 on 2027-01-01). MIL-008 amends the shared wiki publishing of MIL-006 and runs in parallel with the October and November windows: its work started on 2026-10-13 and its decision date is its own Target Date, 2026-11-15. MIL-009 follows MIL-008 and runs from 2026-11-16 to its proposed Target Date, 2026-11-30, confirmed by S01 in chat on 2026-10-14. MIL-010 (code metrics and coverage badges) follows MIL-007 in January 2027, from 2027-01-18 to its Target Date, 2027-01-30, accepted by the user in chat on 2026-10-14.
- MIL-012 (VPN actions for deployment) runs from 2026-10-26 to its Target Date, 2026-11-06, proposed by the author and accepted by S01 in chat on 2026-10-19; it overlaps MIL-002 and MIL-003, which do not touch the runners' network.
- MIL-013 (source code comments are in English) runs from 2026-11-09 to its Target Date, 2026-11-20, proposed by the author and accepted by S01 in chat on 2026-10-19; it overlaps MIL-009, whose work is on wiki callers and does not touch the runners or the reviewer of the check.
- MIL-014 (publish wiki pages as a scoped workflow) runs from 2026-11-23 to its Target Date, 2026-11-27, proposed by the author; it follows MIL-013 so that release 3.0.0 carries one breaking change, and it reverses part of ADR-0009. S01 confirms the dates when accepting it.
- MIL-015 (rename the repository references to git-workflows) runs from 2026-10-28 to its Target Date, 2026-11-06, proposed by the author because the branch protection of `main` required a check named after the old repository name; it overlaps MIL-012. Pull request 218 renamed the live files and the check was removed on 2026-10-27, so the milestone keeps the callers, the check of the old name on the instance, the 16 project documents for S01 and the release. Its documentation task follows the merge of MIL-014. The repository was called `github-action` until its rename; the milestones, ADRs and review records written under that name are not rewritten. Task 8 (added 2026-10-29) names the Gitea secrets `TOKEN_FOR_<host>_<purpose>`; it is reviewed in RC-093.
- MIL-016 (static security scan with OpenGrep as a scoped workflow) runs from 2026-11-30 to its Target Date, 2026-12-11, proposed by the author; it follows MIL-014, whose delivery of scoped workflows it uses, and MIL-013 (release 2.3.0). It traces to objective O8 of the Business Case, added with it (RC-089).
- MIL-017 (validate every repository with a scoped workflow) runs from 2026-12-14 to its Target Date, 2026-12-18, proposed by the author; it follows MIL-016 and uses the delivery of scoped workflows that MIL-014 verified. It traces to objective O4.
- MIL-018 (release any repository with a scoped workflow) runs from 2026-10-29 to its Target Date, 2026-11-05, the dates it was delivered; it traces to objective O4 and describes the secret `TOKEN_FOR_GITEA_RELEASE`. It was planned for 2026-12-21 to 2026-12-30, after MIL-017, and S01 confirmed those dates on 2026-10-29 (RC-092). The scoped release was written and released as 3.0.0 on 2026-10-29, and the trial on three repositories and release 3.1.0 were made on 2026-11-05, so the window moved ahead of MIL-017 (2026-12-14 to 2026-12-18) and its dependency on that milestone is met by the scoped validation that MIL-014 already delivered. The dates were corrected on 2026-11-07 (RC-108); the window now ends before the last decision date 2026-12-26.
- MIL-019 (publish accepted milestones with a scoped workflow) runs from 2027-02-01 to its Target Date, 2027-02-12, proposed by the author; it follows MIL-010 (2027-01-30) because January is full, and S01 may move it ahead of MIL-016. It traces to objective O4 and depends on MIL-014 and MIL-015.
- MIL-020 (release when the changelog changes) runs from 2026-11-06 to its Target Date, 2026-11-13, proposed by the author; it amends ADR-0017 of MIL-018, which was released as 3.0.0 on 2026-10-29, so its dependency is met (the window of MIL-018 was corrected in RC-108). It traces to objective O4. The date is inside the plan window (last decision date 2026-12-26); S01 confirmed it in chat on 2026-11-06 by accepting the milestone (RC-105).
- MIL-021 (CI and CD as two scoped workflows, with a credential scan first) runs from 2026-11-19 to its Target Date, 2026-12-11, proposed by the author; it needs MIL-016 to MIL-020, which are delivered, and renames every required status check, so it is released as 4.0.0 with a migration of the branch rules. It traces to objectives O4 and O8 and to a new objective O9 (a leaked credential stops the pipeline), added by its task 1. The date is inside the plan window (last decision date 2026-12-26); S01 confirms or moves it.
- MIL-022 (the GitHub token of the metadata workflow is `TOKEN_FOR_GITHUB_REPO`) runs from 2026-11-23 to its Target Date, 2026-11-27, proposed by the author; it renames the secret `PAT_FOR_GITHUB` after the framework template (v0.25.0) and RepoFoundry, with no fallback, and is done before the metadata job of MIL-021 is written, so that MIL-021 uses the new name. It traces to objective O4. The date is inside the plan window; S01 confirms or moves it.
- MIL-023 (a repository description fits the search engine limit on Gitea and GitHub) runs from 2026-11-30 to its Target Date, 2026-12-04, proposed by the author; it is a change recorded in issue 380 and needs release 4.0.0 of MIL-021 (delivered 2026-11-22), whose metadata job gets the check, not the gate decision of MIL-021; it runs in parallel with MIL-016, which does not touch that job. It traces to objectives O1 and O3. The date is inside the plan window; accepted by S01 in chat on 2026-11-26.
- MIL-024 (a repository without a changelog ends the release job green) runs from 2026-11-27 to its Target Date, 2026-12-04, proposed by the author; it is a fix of the job `release` found while finishing MIL-023 and needs release 4.1.1, not the gate decision of MIL-023. It traces to objective O4. The date is inside the plan window; accepted by S01 in chat on 2026-11-27.
- MIL-025 (the milestone sync of a project without the submodule creates no duplicates) runs from 2026-11-30 to its Target Date, 2026-12-04, proposed by the author; it is a fix of the scoped sync of MIL-019, for duplicate issues and a duplicate milestone made on 2026-11-27, and needs release 3.0.0, which delivered that sync, and framework release v0.28.0 (published 2026-11-27), not the gate decision of MIL-019. It traces to objective O4. The date is inside the plan window; accepted by S01 in chat on 2026-11-28.
- MIL-026 (the English comments check is a job of the scoped CI) runs from 2026-12-02 to its Target Date, 2026-12-11, proposed by the author; it moves the reusable check of MIL-013 into the CI of MIL-021 and needs release 4.0.0 of MIL-021 (delivered 2026-11-22). It traces to objectives O7 and O9. The date is inside the plan window of MIL-021; accepted by S01 in chat on 2026-12-02.
- MIL-027 (every published wiki has the framework footer) runs from 2026-12-04 to its Target Date, 2026-12-11, proposed by the author; S01 asked for the footer in chat on 2026-12-04. It changes the script of the job `publish-wiki` of MIL-014 and needs release 4.0.0 of MIL-021 (delivered 2026-11-22), whose `cd.yml` runs that job. It traces to objective O2. The date is inside the plan window; accepted by S01 in chat on 2026-12-04.
- MIL-028 (a C# build-and-test job with coverage in the scoped CI) runs from 2026-12-05 to its Target Date, 2026-12-18, proposed by the author; S01 asked for it in chat on 2026-12-05. It adds a job to the `ci.yml` of MIL-021 in the way of MIL-026, and needs release 4.0.0 of MIL-021 (delivered 2026-11-22) and the badge format of ADR-0010; its result is kept on its own branch `coverage` (ADR-0020). It traces to objectives O4 and O5. The date is inside the plan window; accepted by S01 in chat on 2026-12-05.
- MIL-029 (a C# format check in the scoped CI) runs from 2026-12-05 to its Target Date, 2026-12-18, proposed by the author; S01 asked for it in chat on 2026-12-05, so that the format check of a C# repository is handled by the scoped CI. It adds the job `csharp-format` next to `csharp-tests` and reuses the script of MIL-028 (release 4.5.0). It traces to objective O4. The date is inside the plan window; accepted by S01 in chat on 2026-12-05.
- MIL-030 (Python tests with coverage in the scoped CI) runs from 2026-12-06 to its Target Date, 2026-12-22, proposed by the author; S01 asked in chat on 2026-12-05 for scoped test jobs for Python, C, C++ and Rust, as MIL-028 made for C#. It adds two jobs to the `ci.yml` of MIL-021 and moves the publish to the branch `coverage` of MIL-028 into a module the other languages share, so it comes first. It traces to objectives O4 and O5. The date is inside the plan window.
- MIL-031 (C and C++ tests with coverage in the scoped CI) runs from 2026-12-06 to its Target Date, 2026-12-24, and MIL-032 (Rust tests with coverage in the scoped CI) from 2026-12-06 to 2026-12-26, both proposed by the author for the same request. Each needs the shared module of MIL-030 (task 3) and traces to objectives O4 and O5; their first tasks, which list the repositories, can run before it. The dates are inside the plan window, whose last decision is 2026-12-26.
- MIL-033 (the supply-chain checks of a C# repository in the scoped CI) runs from 2026-12-06 to its Target Date, 2026-12-18, proposed by the author; S01 asked for it in chat on 2026-12-05, because a workflow that other repositories could use lives in git-workflows, not in a project's repository. It adds the job `csharp-supply-chain` next to `csharp-tests` and `csharp-format` and reuses the script of MIL-028 and MIL-029 (release 4.7.0). It traces to objective O4. The date is inside the plan window; accepted by S01 in chat on 2026-12-06.
- MIL-034 (a released commit keeps its CI result) runs from 2026-12-07 to its Target Date, 2026-12-18, proposed by the author; S01 asked for it in chat on 2026-12-07, after a `CD` started by hand on a released commit stopped in `wait-for-ci`. It narrows how the wait of MIL-021 reads a commit status and traces to objective O4. The date is inside the plan window; accepted by S01 in chat on 2026-12-07.
- MIL-035 (the remaining long descriptions are corrected) runs from 2026-12-08 to its Target Date, 2026-12-11, proposed by the author; it finishes the host changes that issue 380 records and MIL-023 left out, and uses the delivery of MIL-023 and MIL-024. It traces to objective O1. The date is inside the plan window (last decision date 2026-12-26).
- MIL-036 (the workflows use the current versions of the actions) runs from 2026-12-09 to its Target Date, 2026-12-16, proposed by the author; S01 asked on 2026-12-09 whether every action should move to the newest version, and a trial on the scratch repository showed that `checkout@v7.0.1`, `upload-artifact@v7.0.2` and `download-artifact@v8.0.2` work on this instance, which ADR-0020 had limited to the older ones. It changes the pins of the scoped workflows of MIL-021 and the C# jobs of MIL-028 to MIL-033 and traces to objective O4. The date is inside the plan window (last decision date 2026-12-26).
- MIL-038 (the supply-chain job covers the Windows-only C# projects) runs from 2026-12-09 to its Target Date, 2026-12-16, proposed by the author; S01 chose on 2026-12-09 to close here the gap that `chimney-wise` found: its WinUI project is kept out of the test target, so the job of MIL-033 never checks that project's packages. It extends the script of MIL-033 (release 4.11.0) and traces to objective O4. The date is inside the plan window (last decision date 2026-12-26); accepted by S01 in chat on 2026-12-09.
- MIL-037 (the jobs of the scoped CI run on the runner that fits them) runs from 2026-12-09 to its Target Date, 2026-12-11, proposed by the author; S01 changed the labels of the 17 jobs of `ci.yml` to `ubuntu-light` and `ubuntu-heavy` on 2026-12-09 and asked for a pull request, and a change that touches the tests needs a milestone task. It follows the label of MIL-030 task 8 and comes before task 3 of MIL-036, which changes lines of the same file. It traces to objective O4. The date is inside the plan window (last decision date 2026-12-26).
- MIL-039 (the C# jobs install the patched .NET SDK) runs from 2026-12-10 to its Target Date, 2026-12-17, proposed by the author; S01 asked on 2026-12-10 to update the .NET SDK, because the default 10.0.401 (runtime 10.0.12) lacks four security releases (runtime 10.0.13 to 10.0.16). It changes the default of the C# jobs of MIL-028 to MIL-033 and of the reusable workflow of MIL-007, and traces to objective O4. The date is inside the plan window (last decision date 2026-12-26).
- MIL-040 (a Python repository's dependencies are checked, and a manual `CD` run changes nothing by default) runs from 2026-12-12 to its Target Date, 2026-12-24, proposed by the author; S01 asked on 2026-12-12 to have tasks 4 and 5 of MIL-015 of `sqa-and-qc` built. It needs releases 4.0.0, 4.9.0 and 4.11.0 (delivered). Its workflows merge only after a release holds the scripts, and `sqa-and-qc` decides when that release is made. The date is inside the window.
- MIL-041 (every pull request is checked for its workflows, security baseline and review records) runs from 2026-12-13 to its Target Date, 2026-12-24, proposed by the author; S01 asked on 2026-12-13 to have task 6 of MIL-015 of `sqa-and-qc` built. It needs release 4.0.0 (delivered). Its workflow merges only after a release holds the job script. The date is inside the window.
- MIL-042 (a C# repository's tests start after its format and supply-chain checks) runs from 2026-12-14 to its Target Date, 2026-12-24, proposed by the author; S01 asked for it in chat on 2026-12-14. It changes only the order of the jobs of the scoped `CI`.
- MIL-043 (C and C++ tests are checked for memory leaks with Valgrind) runs from 2026-12-14 to its Target Date, 2026-12-24, proposed by the author; S01 asked for it in chat on 2026-12-14. It extends the job `cpp-tests` of MIL-031 and needs releases 4.13.0 and 4.14.0 (delivered). The date is inside the window.
- MIL-044 (the scan job only scans: language detection is its own job) runs from 2026-12-18 to its Target Date, 2026-12-24, proposed by the author; S01 asked for it in chat on 2026-12-18. It splits the `detect` steps out of the job `secret-scan` of MIL-021 and needs MIL-037 (delivered). The date is inside the window.
- MIL-045 (a trial: the steps of `secret-scan` in a composite action) runs from 2026-12-18 to its Target Date, 2026-12-24, proposed by the author; S01 asked for it in chat on 2026-12-18. It needs MIL-044 (delivered) and changes nothing on `main`. The date is inside the window.
- MIL-046 (the SBOM of a C# repository holds only what it ships) runs from 2026-12-20 to its Target Date, 2026-12-24, proposed by the author; the read-back of MIL-038 found test and benchmark packages in the SBOM of `chimney-wise`, and S01 asked in chat on 2026-12-20 to plan the fix and accepted the plan on 2026-12-21. It changes the SBOM only, not the scan. The date is inside the window.
- MIL-047 (the SBOM of a C# repository names the product) runs from 2027-01-01 to its Target Date, 2027-01-08, proposed by the author; the read-back of MIL-046 found that the SBOM names the generated solution, and S01 asked in chat on 2027-01-01 to do the fix. It needs MIL-046 (released). The date is after 2026-12-26; S01 accepted it with the plan on 2027-01-01.
- Work on a milestone starts only after its `MIL-*` document is `Accepted`.
- Dates were confirmed on 2026-10-10 by S01, standing in for S05 (ADR-0002).

## Gateway Schedule

| Gateway | Document | Window | Decision date | Owner | Stories | Main deliverable | Milestone |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Stabilise the metadata sync | [MIL-001] | 2026-10-05 to 2026-10-17 | 2026-10-17 | S05 | None yet | Single tested workflow, accurate README | [Milestone MIL-001] |
| Onboarding and operations guide | [MIL-002] | 2026-10-19 to 2026-10-31 | 2026-10-31 | S05 | None yet | Verified onboarding, credential and diagnosis guide | [Milestone MIL-002] |
| Shared quality checks | [MIL-003] | 2026-11-02 to 2026-11-14 | 2026-11-14 | S05 | None yet | Reusable quality-check workflow | [Milestone MIL-003] |
| Versioned release and publishing | [MIL-004] | 2026-11-16 to 2026-11-28 | 2026-11-28 | S05 | None yet | Release process and reusable release workflow | [Milestone MIL-004] |
| Wiki and translations | [MIL-005] | 2026-11-30 to 2026-12-12 | 2026-12-12 | S05 | None yet | Wiki pages in English, Danish and Bahasa Malaysia, kept current by every pull request | [Milestone MIL-005] |
| Shared wiki publishing | [MIL-006] | 2026-12-14 to 2026-12-26 | 2026-12-26 | S05 | None yet | Scoped publish-wiki workflow with opt-in, piloted in one other repository | [Milestone MIL-006] |
| Quality checks for C++ and C# | [MIL-007] | 2027-01-04 to 2027-01-16 | 2027-01-16 | S05 | US-001.09, US-001.10 (to extend) | Reusable quality-check workflows for C++ and C#, released | [Milestone MIL-007] |
| Wiki publishing as a reusable workflow | [MIL-008] | 2026-10-13 to 2026-11-15 | 2026-11-15 | S05 | None yet | Reusable publish-wiki-pages workflow, wiki in docs/wiki, scoped workflow deprecated, released as 1.2.2 | [Milestone MIL-008] |
| Migrate the wiki callers and remove the scoped workflow | [MIL-009] | 2026-11-16 to 2026-11-30 | 2026-11-30 | S05 | None yet | Seven repositories publish through a caller, scoped workflow removed, ADR-0004 superseded, released as 2.0.0 | Not created yet (the sync creates it when MIL-009 is Accepted) |
| Code metrics and coverage badges | [MIL-010] | 2027-01-18 to 2027-01-30 | 2027-01-30 | S05 | None yet (task 1 writes them) | Reusable workflow that counts code files and lines of code, reads coverage and commits SVG badges, released | Not created yet (the sync creates it when MIL-010 is Accepted) |
| Fix the defaults of the code metrics workflow | [MIL-011] | 2026-10-14 to 2026-10-23 | 2026-10-23 | S05 | None (technical tasks) | Patch release 2.1.1: the default `tools-ref` of every reusable workflow names a tag that holds its scripts, a test for it, guides and wiki at `@v2`, the framework Badges page without the workaround | Not created yet (the sync creates it when MIL-011 is Accepted) |
| VPN actions for deployment | [MIL-012] | 2026-10-26 to 2026-11-06 | 2026-11-06 | S05 | None (technical tasks) | Release 2.2.0: composite actions `connect-wireguard` and `connect-tailscale` verified on a runner of the instance, with guides, wiki in three languages and the framework templates pinned to the release | Not created yet (the sync creates it when MIL-012 is Accepted) |
| Source code comments are in English | [MIL-013] | 2026-11-09 to 2026-11-20 | 2026-11-20 | S05 | None (technical tasks) | Release 2.3.0: reusable workflow `english-comments.yml` that fails a pull request with a non-English comment and tells the author, with its ADR, tests, guides and wiki, and the rule proposed in the framework | Not created yet (the sync creates it when MIL-013 is Accepted) |
| Publish wiki pages as a scoped workflow | [MIL-014] | 2026-11-23 to 2026-11-27 | 2026-11-27 | S05 | None (technical tasks) | Release 3.0.0: scoped publish-wiki-pages workflow opted into by the docs/wiki folder, reusable workflow and the seven callers removed, ADR-0009 superseded | Not created yet (the sync runs after acceptance) |
| Rename the repository references to git-workflows | [MIL-015] | 2026-10-28 to 2026-11-06 | 2026-11-06 | S05 | None (technical tasks) | Code, configuration and user documentation name TirSystem/git-workflows, callers updated, required checks of main producible, Gitea secrets named TOKEN_FOR_<host>_<purpose>, released | Not created yet (the sync runs after acceptance) |
| Static security scan with OpenGrep as a scoped workflow | [MIL-016] | 2026-11-30 to 2026-12-11 | 2026-12-11 | S05 | None (technical tasks) | Scoped OpenGrep workflow with a pinned rules checkout, ADR-0015, guide, adoption row, wiki in three languages, trial on four repositories, released as the next minor | Not created yet (the sync runs after acceptance) |
| Validate every repository with a scoped workflow | [MIL-017] | 2026-12-14 to 2026-12-18 | 2026-12-18 | S05 | None (technical tasks) | Scoped validate workflow (workflow files and shell scripts), ADR, guide, adoption row, wiki in three languages, trial on four repositories, released as the next minor | Not created yet (the sync runs after acceptance) |
| Release any repository with a scoped workflow | [MIL-018] | 2026-10-29 to 2026-11-05 | 2026-11-05 | S05 | None (technical tasks) | Scoped release workflow, general `release.py`, `TOKEN_FOR_GITEA_RELEASE` described, old `release.yml` removed, dry runs in three repositories, released as the next major | Not created yet (the sync runs after acceptance) |
| Publish accepted milestones with a scoped workflow | [MIL-019] | 2027-02-01 to 2027-02-12 | 2027-02-12 | S05 | None (technical tasks) | Scoped sync-milestones workflow, ADR, guide, copies in the repositories removed, released | [Milestone MIL-019] |
| Release when the changelog changes | [MIL-020] | 2026-11-06 to 2026-11-13 | 2026-11-13 | S05 | None (technical tasks); US-001.21 to US-001.23 | The release starts on a push that changes `CHANGELOG.md`, waits for the validation of the same commit, and is a green no-op for a version already tagged; ADR-0017 amended; released by merging | Not created yet (the sync runs after acceptance) |
| CI and CD as two scoped workflows, with a credential scan first | [MIL-021] | 2026-11-19 to 2026-12-11 | 2026-12-11 | S05 | US-001.24 to US-001.26 | `ci.yml` (credential scan first, then validate, scan and release check) and `cd.yml` (release, milestones, wiki, metadata); the six scoped files removed; ADR-0019; branch rules migrated; released as 4.0.0 | Not created yet (the sync runs after acceptance) |
| The GitHub token of the metadata workflow is TOKEN_FOR_GITHUB_REPO | [MIL-022] | 2026-11-23 to 2026-11-27 | 2026-11-27 | S05 | None (technical tasks) | `sync-github-metadata` reads the secret `TOKEN_FOR_GITHUB_REPO` and no longer `PAT_FOR_GITHUB`; framework pin v0.25.0; documents and a Breaking changelog entry; the organization secret created by S01 before the merge | Not created yet (the sync runs after acceptance) |
| A repository description fits the search engine limit | [MIL-023] | 2026-11-30 to 2026-12-04 | 2026-12-04 | S05 | US-001.27 (task 1 writes it) | The length rule in two guides, a warning from the metadata sync, a verified way for an edit to reach the GitHub mirror, released as the next minor | Not created yet (the sync runs after acceptance) |
| A repository without a changelog ends the release job green | [MIL-024] | 2026-11-27 to 2026-12-04 | 2026-12-04 | S05 | None (technical tasks) | The job `release` ends green with a message where there is no `CHANGELOG.md`, released as a patch | Not created yet (the sync runs after acceptance) |
| The milestone sync creates no duplicates | [MIL-025] | 2026-11-30 to 2026-12-04 | 2026-12-04 | S05 | None (technical tasks) | The scoped sync clones framework v0.28.0 where there is no submodule, released as a patch | Not created yet (the sync runs after acceptance) |
| The English comments check is a job of the scoped CI | [MIL-026] | 2026-12-02 to 2026-12-11 | 2026-12-11 | S05 | None (technical tasks) | A job `english-comments` in `ci.yml` after `secret-scan`, report-only, with a file to opt out, one script shared with the reusable workflow, released as two minor versions (the script, then the job) | Not created yet (the sync runs after acceptance) |
| Every published wiki has the framework footer | [MIL-027] | 2026-12-04 to 2026-12-11 | 2026-12-11 | S05 | None (technical tasks) | The job `publish-wiki` publishes the framework footer as the page `_Footer` where a repository has none, ADR-0013 amended, released as the next minor | #435 to #439 |
| A C# repository is built and tested by the scoped CI | [MIL-028] | 2026-12-05 to 2026-12-18 | 2026-12-18 | S05 | None (technical tasks) | The jobs `csharp-tests` (read-only) and `csharp-coverage` in `ci.yml` after `secret-scan` that run only in a C# repository, fail on a failed build or test, and on a push to `main` keep the coverage on the branch `coverage`; ADR-0020; released as two minor versions (the script, then the jobs) | #446 to #452 |
| A C# repository's formatting is checked by the scoped CI | [MIL-029] | 2026-12-05 to 2026-12-18 | 2026-12-18 | S05 | None (technical tasks) | The job `csharp-format` (read-only) in `ci.yml` after `secret-scan` that runs only in a C# repository and fails when `dotnet format --verify-no-changes` would change a file; the opt-out file `.csharp-format-off`; ADR-0021; released as two minor versions (the script in 4.6.0, then the job) | #467 to #473 |
| A Python repository is tested by the scoped CI | [MIL-030] | 2026-12-06 to 2026-12-22 | 2026-12-22 | S05 | None (technical tasks) | The jobs `python-tests` (read-only) and `python-coverage` in `ci.yml` after `secret-scan` that run only in a Python project with tests, fail on a failed install or test, and on a push to `main` keep the coverage in the folder `python/` of the branch `coverage`; the publish shared by every language; ADR-0022; released as two minor versions (the script, then the jobs); the format check before the tests for C# and Python (ADR-0024, tasks 9 to 11) | #480 to #486, #520, #525 to #527 |
| A C or C++ repository is built and tested by the scoped CI | [MIL-031] | 2026-12-06 to 2026-12-24 | 2026-12-24 | S05 | None (technical tasks) | The jobs `cpp-tests` (read-only) and `cpp-coverage` in `ci.yml` that run only in a CMake project with tests (`ctest`, `gcovr`) and keep the coverage in the folder `cpp/` of the branch `coverage`; an ADR; two releases | Not created yet (the sync runs after acceptance) |
| A Rust repository is tested by the scoped CI | [MIL-032] | 2026-12-06 to 2026-12-26 | 2026-12-26 | S05 | None (technical tasks) | The jobs `rust-tests` (read-only) and `rust-coverage` in `ci.yml` that run only in a Cargo project (`cargo llvm-cov`) and keep the coverage in the folder `rust/` of the branch `coverage`; an ADR; two releases | Not created yet (the sync runs after acceptance) |
| A C# repository's supply chain is checked by the scoped CI | [MIL-033] | 2026-12-06 to 2026-12-18 | 2026-12-18 | S05 | None (technical tasks) | The job `csharp-supply-chain` (read-only) in `ci.yml` after `secret-scan` that runs only in a C# repository: the restore in locked mode where lock files are tracked, the vulnerable-package scan and the CycloneDX SBOM kept as the artifact `sbom`; the opt-out file `.csharp-supply-chain-off`; ADR-0023; two minor releases (the script, then the job) | #508 to #514 |
| A released commit keeps its CI result | [MIL-034] | 2026-12-07 to 2026-12-18 | 2026-12-18 | S05 | None (technical tasks) | `wait-for-ci` and the release validation pass over a `skipped` status with no run behind it; ADR-0019 amended; a patch release | Not created yet (the sync runs after acceptance) |
| The remaining long descriptions are corrected | [MIL-035] | 2026-12-08 to 2026-12-11 | 2026-12-11 | S05 | None (technical tasks) | New descriptions for 25 repositories and `schema-json`, 36 GitHub mirrors brought up to date and read back, an issue in `repo-foundry` | Not created yet (the sync runs after acceptance) |
| The workflows use the current versions of the actions | [MIL-036] | 2026-12-09 to 2026-12-16 | 2026-12-16 | S05 | None (technical tasks) | `checkout` 7.0.1, `upload-artifact` 7.0.2 and `download-artifact` 8.0.2 in every workflow of this repository, ADR-0020 amended, the C# job pair tried on the scratch repository on every kind of runner, a minor release and three repositories read back | Not created yet (the sync runs after acceptance) |
| The supply-chain job covers the Windows-only C# projects | [MIL-038] | 2026-12-09 to 2026-12-16 | 2026-12-16 | S05 | None (technical tasks) | The optional root file `.csharp-supply-chain-project` names the target of `csharp-supply-chain` alone; a target with a Windows project is restored, written to the SBOM and scanned with Windows targeting enabled; ADR-0023 amended; a minor release, read back in `chimney-wise` | Not created yet (the sync runs after acceptance) |
| The jobs of the scoped CI run on the runner that fits them | [MIL-037] | 2026-12-09 to 2026-12-11 | 2026-12-11 | S05 | None (technical tasks) | `runs-on` of the 17 jobs of `ci.yml` (six on `ubuntu-heavy`, eleven on `ubuntu-light`), the tests, README, wiki pages and changelog entry, a minor release and three repositories read back with the time each job waited | Not created yet (the sync runs after acceptance) |
| The C# jobs install the patched .NET SDK | [MIL-039] | 2026-12-10 to 2026-12-17 | 2026-12-17 | S05 | None (technical tasks) | The default SDK of the C# jobs and of `quality-checks-csharp.yml` moves from 10.0.401 to 10.0.405, tried first on every C# repository that uses it; ADR-0020 amended with the rule for later patches; a release, read back in two C# repositories | Not created yet (the sync runs after acceptance) |
| Python dependencies are checked, and a manual CD run changes nothing by default | [MIL-040] | 2026-12-12 to 2026-12-24 | 2026-12-24 | S05 | None (technical tasks) | The job `python-supply-chain` (ADR-0027) and a dry run of a manual `CD` (ADR-0017); scripts first, workflows after a release | Not created yet (the sync runs after acceptance) |
| Every pull request is checked for its workflows, security baseline and review records | [MIL-041] | 2026-12-13 to 2026-12-24 | 2026-12-24 | S05 | None (technical tasks) | The job `framework-checks` (ADR-0028); script first, workflow after a release | Not created yet (the sync runs after acceptance) |
| A C# repository's tests start after its format and supply-chain checks | [MIL-042] | 2026-12-14 to 2026-12-24 | 2026-12-24 | S05 | None (technical tasks) | The changed order of the C# jobs in `ci.yml` (amendment of ADR-0023) and a recorded run | Not started |
| C and C++ tests are checked for memory leaks | [MIL-043] | 2026-12-14 to 2026-12-24 | 2026-12-24 | S05 | None (technical tasks) | Valgrind in the job `cpp-tests`; an ADR; one release | Not created yet (the sync runs after acceptance) |
| The scan job only scans: language detection is its own job | [MIL-044] | 2026-12-18 to 2026-12-24 | 2026-12-24 | S05 | None (technical tasks) | The job `detect`; `CD` waits for it; an ADR amendment; one release | Not created yet (the sync runs after acceptance) |
| A trial of a composite action for one job of `CI` | [MIL-045] | 2026-12-18 to 2026-12-24 | 2026-12-24 | S05 | None (technical tasks) | A trial action on a branch, its read-back and a verdict; no release | Not created yet (the sync runs after acceptance) |
| The SBOM of a C# repository holds only what it ships | [MIL-046] | 2026-12-20 to 2026-12-24 | 2026-12-24 | S05 | None (technical tasks) | The amendment of ADR-0023, the changed SBOM step, a patch release and the SBOM of `chimney-wise` read again | Not created yet (the sync runs after acceptance) |
| The SBOM of a C# repository names the product | [MIL-047] | 2027-01-01 to 2027-01-08 | 2027-01-08 | S05 | None (technical tasks) | The changed SBOM command, a patch release and the SBOM of `chimney-wise` read again | Not created yet (the sync runs after acceptance) |

```plantuml
@startgantt
Project starts 2026-10-05
[MIL-001 Stabilise] starts 2026-10-05 and ends 2026-10-17
[MIL-002 Onboarding] starts 2026-10-19 and ends 2026-10-31
[MIL-003 Quality checks] starts 2026-11-02 and ends 2026-11-14
[MIL-004 Release] starts 2026-11-16 and ends 2026-11-28
[MIL-001 Go/No-Go] happens 2026-10-17
[MIL-002 Go/No-Go] happens 2026-10-31
[MIL-003 Go/No-Go] happens 2026-11-14
[MIL-004 Go/No-Go] happens 2026-11-28
[MIL-005 Wiki] starts 2026-11-30 and ends 2026-12-12
[MIL-005 Go/No-Go] happens 2026-12-12
[MIL-006 Shared wiki] starts 2026-12-14 and ends 2026-12-26
[MIL-006 Go/No-Go] happens 2026-12-26
[MIL-007 C++ and C#] starts 2027-01-04 and ends 2027-01-16
[MIL-007 Go/No-Go] happens 2027-01-16
[MIL-008 Reusable wiki workflow] starts 2026-10-13 and ends 2026-11-15
[MIL-008 Go/No-Go] happens 2026-11-15
[MIL-009 Migrate and remove] starts 2026-11-16 and ends 2026-11-30
[MIL-009 Go/No-Go] happens 2026-11-30
[MIL-010 Badges] starts 2027-01-18 and ends 2027-01-30
[MIL-010 Go/No-Go] happens 2027-01-30
[MIL-011 Defaults fix] starts 2026-10-14 and ends 2026-10-23
[MIL-011 Go/No-Go] happens 2026-10-23
[MIL-012 VPN actions] starts 2026-10-26 and ends 2026-11-06
[MIL-012 Go/No-Go] happens 2026-11-06
[MIL-013 English comments] starts 2026-11-09 and ends 2026-11-20
[MIL-013 Go/No-Go] happens 2026-11-20
[MIL-014 Scoped wiki] starts 2026-11-23 and ends 2026-11-27
[MIL-014 Go/No-Go] happens 2026-11-27
[MIL-015 Rename] starts 2026-10-28 and ends 2026-11-06
[MIL-015 Go/No-Go] happens 2026-11-06
[MIL-016 OpenGrep] starts 2026-11-30 and ends 2026-12-11
[MIL-016 Go/No-Go] happens 2026-12-11
[MIL-017 Validate] starts 2026-12-14 and ends 2026-12-18
[MIL-017 Go/No-Go] happens 2026-12-18
[MIL-018 Release] starts 2026-10-29 and ends 2026-11-05
[MIL-018 Go/No-Go] happens 2026-11-05
[MIL-020 Changelog release] starts 2026-11-06 and ends 2026-11-13
[MIL-020 Go/No-Go] happens 2026-11-13
[MIL-021 CI and CD] starts 2026-11-19 and ends 2026-12-11
[MIL-021 Go/No-Go] happens 2026-12-11
[MIL-022 Token rename] starts 2026-11-23 and ends 2026-11-27
[MIL-022 Go/No-Go] happens 2026-11-27
[MIL-023 Description length] starts 2026-11-30 and ends 2026-12-04
[MIL-023 Go/No-Go] happens 2026-12-04
[MIL-024 No changelog] starts 2026-11-27 and ends 2026-12-04
[MIL-024 Go/No-Go] happens 2026-12-04
[MIL-025 Framework v0.28.0] starts 2026-11-30 and ends 2026-12-04
[MIL-025 Go/No-Go] happens 2026-12-04
[MIL-026 English comments in CI] starts 2026-12-02 and ends 2026-12-11
[MIL-026 Go/No-Go] happens 2026-12-11
[MIL-027 Wiki footer] starts 2026-12-04 and ends 2026-12-11
[MIL-027 Go/No-Go] happens 2026-12-11
[MIL-028 C# tests in CI] starts 2026-12-05 and ends 2026-12-18
[MIL-028 Go/No-Go] happens 2026-12-18
[MIL-029 C# format in CI] starts 2026-12-05 and ends 2026-12-18
[MIL-029 Go/No-Go] happens 2026-12-18
[MIL-030 Python tests in CI] starts 2026-12-06 and ends 2026-12-22
[MIL-030 Go/No-Go] happens 2026-12-22
[MIL-031 C and C++ tests in CI] starts 2026-12-06 and ends 2026-12-24
[MIL-031 Go/No-Go] happens 2026-12-24
[MIL-032 Rust tests in CI] starts 2026-12-06 and ends 2026-12-26
[MIL-032 Go/No-Go] happens 2026-12-26
[MIL-033 C# supply chain in CI] starts 2026-12-06 and ends 2026-12-18
[MIL-033 Go/No-Go] happens 2026-12-18
[MIL-034 Released commit keeps its CI result] starts 2026-12-07 and ends 2026-12-18
[MIL-034 Go/No-Go] happens 2026-12-18
[MIL-035 Descriptions] starts 2026-12-08 and ends 2026-12-11
[MIL-035 Go/No-Go] happens 2026-12-11
[MIL-036 Action versions] starts 2026-12-09 and ends 2026-12-16
[MIL-036 Go/No-Go] happens 2026-12-16
[MIL-038 Supply chain of Windows projects] starts 2026-12-09 and ends 2026-12-16
[MIL-038 Go/No-Go] happens 2026-12-16
[MIL-037 Runner labels] starts 2026-12-09 and ends 2026-12-11
[MIL-037 Go/No-Go] happens 2026-12-11
[MIL-039 Patched .NET SDK] starts 2026-12-10 and ends 2026-12-17
[MIL-039 Go/No-Go] happens 2026-12-17
[MIL-040 Python scan and dry run] starts 2026-12-12 and ends 2026-12-24
[MIL-040 Go/No-Go] happens 2026-12-24
[MIL-041 Framework checks job] starts 2026-12-13 and ends 2026-12-24
[MIL-041 Go/No-Go] happens 2026-12-24
[MIL-042 C# job order] starts 2026-12-14 and ends 2026-12-24
[MIL-042 Go/No-Go] happens 2026-12-24
[MIL-043 Valgrind in cpp-tests] starts 2026-12-14 and ends 2026-12-24
[MIL-044 Detect job in CI] starts 2026-12-18 and ends 2026-12-24
[MIL-045 Composite action trial] starts 2026-12-18 and ends 2026-12-24
[MIL-046 SBOM of shipped projects] starts 2026-12-20 and ends 2026-12-24
[MIL-047 SBOM subject name] starts 2027-01-01 and ends 2027-01-08
[MIL-043 Go/No-Go] happens 2026-12-24
[MIL-044 Go/No-Go] happens 2026-12-24
[MIL-045 Go/No-Go] happens 2026-12-24
[MIL-046 Go/No-Go] happens 2026-12-24
[MIL-047 Go/No-Go] happens 2027-01-08
@endgantt
```

## Scope Coverage

| Business Case scope item | Gateway |
| --- | --- |
| Validation of workflow files and their documentation | [MIL-001] |
| Documentation for DevOps professionals | [MIL-002] |
| Gitea Actions workflows for software engineers (quality checks) | [MIL-003] |
| Gitea Actions workflows for software engineers (release and publishing) | [MIL-004] |
| Wiki pages in English, Danish and Bahasa Malaysia | [MIL-005] |
| The wiki publisher shared with other repositories through scoped delivery | [MIL-006] |
| Gitea Actions workflows for software engineers (quality checks for C++ and C#) | [MIL-007] |
| The wiki publisher as a workflow that repositories call, from docs/wiki | [MIL-008] |
| Moving every publishing repository to the called workflow and removing the scoped one | [MIL-009] |
| A shared workflow for code metrics and coverage badges | [MIL-010], [MIL-011] |
| Shared composite actions that connect a deployment job to a private network through WireGuard or Tailscale | [MIL-012] |
| A shared workflow that checks that comments in source code are in English and tells the author | [MIL-013] |
| The wiki publisher as a scoped workflow again, opt-in by the docs/wiki folder, without callers | [MIL-014] |
| The references to the repository name (workflows, documentation, callers) follow its rename to git-workflows | [MIL-015] |
| A free static security scan (OpenGrep) as a scoped workflow | [MIL-016] |
| Every repository is validated by the same scoped workflow, with one status name | [MIL-017] |
| Any repository is released by one scoped workflow with a described token | [MIL-018] |
| Accepted milestones are published by one scoped workflow, with no copy per repository | [MIL-019] |
| A release is made when the changelog of a repository changes, with no run started by hand | [MIL-020] |
| The scoped checks run as one CI and one CD pipeline, and a credential stops the CI before its other checks | [MIL-021] |
| The GitHub token of the metadata workflow has the name the framework gives it, `TOKEN_FOR_GITHUB_REPO` | [MIL-022] |
| A repository description meets the search engine limit on Gitea and its GitHub mirror, and one that does not is reported | [MIL-023] |
| A release is made when the changelog of a repository changes: a repository without one is not released and its pipeline stays green | [MIL-024] |
| The milestone sync of a repository without the framework submodule creates no duplicate milestone or issue when the host does not answer | [MIL-025] |
| The comments of a pull request are checked for English by the scoped `CI`, with no caller file, after the credential scan | [MIL-026] |
| Every wiki published by the scoped `CD` shows the same framework footer, and a repository can replace it | [MIL-027] |
| Every C# repository of the organisation is built and tested on each pull request, and keeps its coverage on the branch `coverage` | [MIL-028] |
| Every C# repository of the organisation has its formatting checked on each pull request, by its own `.editorconfig` | [MIL-029] |
| Every Python repository with tests is tested on each pull request and keeps its coverage on the branch `coverage` | [MIL-030] |
| Every CMake repository with tests is built and tested on each pull request and keeps its coverage on the branch `coverage` | [MIL-031] |
| Every Cargo repository is tested on each pull request and keeps its coverage on the branch `coverage` | [MIL-032] |
| Every C# repository of the organisation has its lock files, its vulnerable packages and its SBOM checked on each pull request, with no workflow of its own | [MIL-033] |
| A run of `CD` started by hand or run again on a released commit does its jobs, and nothing is published from an unchecked commit | [MIL-034] |
| The public repositories and their GitHub mirrors serve descriptions that search engines accept | [MIL-035] |
| Every workflow of this repository uses the current versions of the checkout and artifact actions, and the CI of a C# repository, another repository and this one stays green | [MIL-036] |
| A C# repository whose Windows-only project is not tested on Linux still has that project's packages in its SBOM and in the vulnerability scan | [MIL-038] |
| The jobs of the scoped CI start on the runner label that fits them, and the CI of a C# repository, another repository and this one stays green | [MIL-037] |
| Every C# repository that uses the default SDK is tested and checked on a .NET runtime with no published vulnerability fixed since | [MIL-039] |
| A Python repository's dependencies are scanned and listed in an SBOM, and a manual run of the publishing pipeline writes nothing unless asked | [MIL-040] |
| Every pull request of a repository with the framework is checked for its workflows, security baseline and review records | [MIL-041] |
| The tests of a C# repository start after its format and supply-chain checks have ended | [MIL-042] |
| A C or C++ repository whose tests leak memory is found by the scoped CI | [MIL-043] |
| The credential scan is separate from the detection of the languages of a repository | [MIL-044] |
| Whether a job's steps can live in a file of their own is known before the scoped workflows are split | [MIL-045] |
| The SBOM of a C# repository lists no package that only its tests or benchmarks use | [MIL-046] |
| The SBOM of a C# repository names the product it describes | [MIL-047] |

## Dependencies

```
MIL-001 → MIL-002 → MIL-003 → MIL-004
            MIL-002 → MIL-005 → MIL-006
   MIL-003 + MIL-004 → MIL-007
                      MIL-006 → MIL-008 → MIL-009
   MIL-003 + MIL-004 → MIL-010 → MIL-011
   MIL-004 + MIL-011 → MIL-012
   MIL-004 + MIL-010 + MIL-011 → MIL-013
                 MIL-009 + MIL-013 → MIL-014
                 MIL-013 + MIL-014 → MIL-016
                 MIL-016 + MIL-014 → MIL-017 → MIL-018
                 MIL-014 + MIL-015 + MIL-010 → MIL-019
                                  MIL-018 → MIL-020
                    MIL-019 + MIL-020 → MIL-021
                  (MIL-022 before the metadata job of MIL-021)
                     MIL-002 + release 4.0.0 of MIL-021 → MIL-023
          MIL-020 + release 4.1.1 of MIL-023 → MIL-024
       release 3.0.0 of MIL-019 + framework release v0.28.0 → MIL-025
                     MIL-013 + release 4.0.0 of MIL-021 → MIL-026
                     MIL-014 + release 4.0.0 of MIL-021 → MIL-027
              ADR-0010 + release 4.0.0 of MIL-021 → MIL-028
                                release 4.5.0 of MIL-028 → MIL-029
                                release 4.5.2 of MIL-028 → MIL-030
                                  task 3 of MIL-030 → MIL-031, MIL-032
                                release 4.7.0 of MIL-029 → MIL-033
                                                 MIL-021 → MIL-034
                                     ADR-0020 + MIL-021 → MIL-036
                                release 4.11.0 of MIL-033 → MIL-038
                        release 4.9.0 of MIL-030 → MIL-037 → MIL-036 task 3
                  MIL-007 + MIL-028 + MIL-029 + MIL-033 → MIL-039
               releases 4.0.0, 4.9.0 and 4.11.0 → MIL-040
                                release 4.0.0 → MIL-041
          MIL-028 + MIL-029 + MIL-033 → MIL-042
                      releases 4.13.0 and 4.14.0 → MIL-043
                      MIL-037 → MIL-044
                      MIL-044 → MIL-045
                       MIL-033 + MIL-038 → MIL-046
                       MIL-046 → MIL-047
```

A No-Go moves every later window by the rework time of the failed milestone.

## Plan Risks

| Risk | Impact | Mitigation |
| --- | --- | --- |
| The runner cannot provide the C++ or C# tools (MIL-007) | The workflows need a custom runner image or a longer install | MIL-007 task 2 verifies it first; the ADR of task 3 says what a build-dependent check needs from the caller. |
| Reusable workflow support is missing on the instance | MIL-003 and MIL-004 change shape | Verify first in each milestone (MIL-002 task 2, MIL-003 task 1); fall back to copied templates. |
| Eight repositories still publish through the scoped workflow that MIL-008 deprecates (MIL-008 task 5) | Removing it would stop their wikis | It is deprecated and kept; a follow-up milestone migrates them and removes it in a major release (RC-061). |
| An organisation has no `TOKEN_FOR_GITEA_WIKI` secret, or a repository fails its first run (MIL-009 tasks 3 and 4) | The wiki of that repository stops updating | MIL-009 task 5 reads each wiki back after the first run; the scoped workflow is removed only after every repository passes. |
| The token of a run cannot push to a `badges` branch, or the SVG does not render on the mirror (MIL-010) | The delivery of the badges changes shape | MIL-010 task 3 verifies it first; fall back to a badge file in a path of the default branch or to a run artifact. |
| The runner cannot give a job `NET_ADMIN` and `/dev/net/tun`, or `tailscaled` does not survive to the next step (MIL-012) | The actions need another shape (a different start of the daemon, or userspace mode only) | MIL-012 tasks 2 to 4 verify it first on a runner of the instance; the release waits for criteria 2 and 3. |
| The check calls a correct comment non-English, or misses a Danish or Malay one (MIL-013) | Authors lose trust in the check, or it is turned off | MIL-013 tasks 1 and 2 measure the method on a corpus before anything is built, and the exception marker and the allowed-words file (criterion 4) take care of the rest. |
| A repository with a `docs/wiki/` folder starts publishing a wiki its owner did not want, or its first scoped run fails (MIL-014) | An unwanted wiki is written with the organization token, or a wiki stops updating | MIL-014 tasks 2 and 6 list every repository with the folder before the release and read each wiki back after its first run; the reusable workflow stays at `v2` for a repository that needs it. |
| OpenGrep finds too many false positives, or its rules (a December 2024 fork under LGPL-2.1 with the Commons Clause) cannot be used or are too old (MIL-016) | Authors learn to ignore the scan, or the scan has to be removed | MIL-016 task 3 reads the licences from the sources before anything is built, and task 7 counts the false positives on four repositories before the blocking severity is set. |
| The validation blocks repositories it should not (MIL-017), or the status name differs between repositories | Release is refused in a repository that is fine, or reads a status that is not there | MIL-017 task 1 records the name the instance gives before anything is built, and task 6 counts false positives on four repositories before the release |
| The token `TOKEN_FOR_GITEA_RELEASE` can write more than tags and release pages, or its absence stops every release (MIL-018) | A leaked token changes code, or releases stop | MIL-018 tasks 1 and 5 measure what the token needs, describe the scope for a dedicated user and the rotation, and the dry runs of task 6 fail early with a message that names the secret |
| Security review by S05 is a bottleneck | Milestone decisions slip | Keep milestones small and plan review time before each decision date. |
| A release started by a push races with the validation of the same commit, or releases an entry nobody meant to publish (MIL-020) | A release from an unchecked commit, or a tag made by a changelog edit | The release waits for `Validate / validate (push)` of the commit and refuses on red or timeout; only a new numbered entry without a tag releases; the pull request check keeps the changelog valid. |
| Renaming the status checks blocks pull requests in every repository, or the credential scan blocks work on a finding nobody knew about (MIL-021) | Nobody can merge, or a repository is red on the day of the release | MIL-021 tasks 3 and 4 find out how the instance loads the scoped files and stage the switch-over; task 6 counts the findings of every repository before the scan fails anything; task 11 changes the branch rules after a dry run and the user's go-ahead |
| The metadata workflow runs on `main` before the organization secret `TOKEN_FOR_GITHUB_REPO` exists, or a repository still has only `PAT_FOR_GITHUB` (MIL-022) | The nightly metadata run fails with "missing or empty", and the GitHub mirrors keep an old description | MIL-022 task 5 creates the new secret before the merge and keeps the old one until the run on `main` is green; the message names the new secret. |
| A description is edited on Gitea and nothing copies it to the GitHub mirror until the next push or manual start, because the daily schedule may not start the scoped CD (MIL-023) | The mirror keeps an old, too long description, and Bing keeps reporting it | MIL-023 task 4 establishes whether the schedule runs and task 5 reads both hosts back; the guides name the step that copies an edit |
| A repository that means to release has lost or misnamed its `CHANGELOG.md` and the run ends green (MIL-024) | A missing release goes unnoticed | The message in the log says that nothing is released and why; a version named by hand and a `CHANGELOG_FILE` that is set stay red. |
| The newer sync script stops at the first refused request (MIL-025) | A run leaves the later milestones unpublished until it is run again | The job stays red as before; a new run finishes, because items are matched by title. |
| A scoped English comments job fails the `CI` of every repository on its first non-English comment, or runs twice where a repository still calls the reusable workflow (MIL-026) | Every pull request in the organisation turns red, or gets two comments | The job reports and ends green until a later milestone makes it block; tasks 1 and 2 list the callers and find out whether one comment or two is written; a repository opts out with a file. |
| The footer changes every wiki of the organisation at its next publish, or the instance does not show a `_Footer` page or strips its HTML (MIL-027) | A repository gets a footer it did not want, or a footer without its links | Task 1 finds out how the instance shows the page before the script changes; a repository's own `_Footer.md` wins over the default. |
| The job runs in every repository and is required by the pattern `TirSystem/git-workflows: *`, so a wrong detection or a slow SDK install blocks or delays merges everywhere (MIL-028) | Pull requests in repositories that are not C# are blocked or slowed | Task 1 finds out how a skipped job counts for the required pattern; the job ends at once where there is no C# project or there is `.csharp-tests-off`; a repository that is not C# is read back in task 7. |
| The format check turns red every C# repository whose code is not formatted by its own `.editorconfig` (MIL-029) | Pull requests in those repositories are blocked until the code is formatted | Task 1 lists the repositories it would turn red before the job is released; they are fixed or opted out with `.csharp-format-off` first, or the release is a major one (decision 4). Task 1 found none on 2026-12-05 (ADR-0021). |
| The test jobs turn red every repository of the instance whose tests fail on the runner, or run the tests twice where a repository's own workflow runs them (MIL-030 to MIL-032) | Pull requests in those repositories are blocked, or wait longer | Task 1 of each milestone lists the repositories and the result of the job's command on their `main` before the job is released; those it would turn red are fixed or opted out with the language's `-tests-off` file first, or the release is a major one. A repository's own test workflow is left to that repository. Task 1 of MIL-030 found ten Python repositories on 2026-12-06: nine are opted out with `.python-tests-off`, and `sports-club-management` is left to S01. |
| The supply-chain job turns red every C# repository with an out-of-date lock file or a package with a known vulnerability, and a new advisory can turn a repository red without a change of its own (MIL-033) | Pull requests in those repositories are blocked until the package is updated or the lock file restored | Task 1 lists the repositories it would turn red before the job is released (none on 2026-12-06, ADR-0023); they are fixed or opted out with `.csharp-supply-chain-off` first, or the release is a major one (decision 4); the log names the package and the advisory. |
| Starting `CD` by hand in many repositories runs every job, so a repository could release or publish something nobody meant to, and the runs queue on the runners (MIL-035) | An unwanted release, or other runs wait | One repository is tried first; a repository with a `CHANGELOG.md` is looked at before its start; the milestone sync is a dry run; the starts are made a few at a time. |
| A new version of an action turns the CI of every repository red at once, because the scoped workflows run everywhere, or the PC runner fails to download a version it has not cached (MIL-036) | Pull requests in all repositories are blocked until the pins are restored | The job pair is tried on the scratch repository on every kind of runner and the new versions are put in the runner caches before the merge (tasks 2 and 3); three repositories are read back after the release; a red job caused by an action is answered by a patch release that restores the old pins the same day. |
| Windows targeting on the Linux runner restores packages that only Windows uses (the Windows App SDK, the Native AOT packs), so the job of such a repository takes longer, and a lock file written on Windows does not match the runner for a Native AOT project (MIL-038) | A slower check, or a red locked restore in a repository that adds the file | The setting is used only for a target with a Windows project and only where the repository adds the file; the trial of task 1 took under two minutes for the restore of `chimney-wise`, inside the job's 20 minutes; the README and the adoption rule name the runtime identifier `linux-x64` that makes the lock file match. |
| A job gets a label that no online runner has, or the light runners are too few for the eleven light jobs, so pull requests in every repository wait (MIL-037) | Pull requests in all repositories are blocked until a runner takes the jobs | The runner list of the instance is read when the change is reviewed and the day of the release; the time each job waited is read back in three repositories; a job that waits more than 10 minutes is answered by a patch release that restores the labels the same day. |
| The new SDK turns a C# repository red, through a changed analyzer, format rule or restore, in every repository that uses the default at once (MIL-039) | Pull requests in those repositories are blocked until they are fixed or pin their SDK | Task 1 tries SDK 10.0.405 on every C# repository that uses the default before the change; a red one makes the release Breaking (ADR-0020 amendment, decision 2) or is fixed first; a repository can pin its SDK in `global.json` |
| The scan turns red every Python repository with a package that has a known vulnerability, and the workflows are merged before the scripts are released (MIL-040) | Pull requests in those repositories are blocked, or every Python repository fails on a command that does not exist | MIL-040 criteria 6 and 7: the workflows merge after the release, and the scan is tried on the Python repositories first |
| The review check turns red a repository that sets a start number, or the job cannot fetch the private framework (MIL-041) | Pull requests are blocked | MIL-041 criterion 6: the checks are run on every repository before the release; the job names a missing secret |
| The tests of a C# repository wait for the supply-chain check, so a run takes longer where the heavy runners are busy, in every C# repository at once (MIL-042) | Slower pull requests | MIL-042 criterion 5 records the time; the earlier order is one line to restore |
| The Valgrind check turns red a C or C++ repository that leaks, or reports findings from a build tool, or the install fails (MIL-043) | Pull requests in those repositories are blocked | MIL-043 criteria 2, 3 and 5: a recorded run proves what is judged, the repositories are tried before the release, and `.cpp-valgrind-off` opts one out |
| A language job runs where it did not, or not where it did, after the split, or `CD` releases from a commit whose `detect` is red (MIL-044) | A repository gets the wrong checks, or a release goes out unchecked | MIL-044 criteria 3, 5 and 6: offline tests of the workflow shape and the wait, and a read-back in four scratch repositories |
| A caller's runner keeps an old copy of a composite action after its tag has moved (MIL-045) | A fix or a security change does not reach the repositories | MIL-045 criterion 3 is tried before any job is split |
| Leaving out every project under `tests/` also leaves out shipped code that a repository keeps there (MIL-046) | Its SBOM misses packages that it ships | The log names each project left out, and the scan still reads all of them |

## Open Issues

- The P1 candidates are written as brief use cases (UC-001 to UC-004) with a use case diagram (UCD-001) and user stories (US-001). The P2 and P3 candidates have no use case document yet.

## Appendix: Use Case Candidates and Prioritisation

This appendix evaluates the candidate use cases against the repository as it
is today. It is analysis, not a use case document; formal use cases follow in
MIL-002 task 1. Priority: P1 do first, P2 next, P3 later.

**Recommended order:** (1) Synchronize repository metadata, because it is
the only implemented capability and has a defect, (2) Configure workflow
credentials, (3) Onboard a repository, (4) Diagnose a failed workflow, then
(5) Run project quality checks and (6) Release a reusable workflow. The first
four make the existing workflow dependable and adoptable; the others add new
workflows and only pay off once adoption works.

Current repository state used for the status column: one workflow
(`sync-github-metadata`), one manual probe script (`tests/test_.ps1`), no CI,
no tests, no release process.

| # | Use case | Actor | Priority | Status today |
| --- | --- | --- | --- | --- |
| 1 | Synchronize repository metadata | DevOps professional (S05) | P1 | Implemented in `.gitea/scoped_workflows/`; script has a syntax error |
| 2 | Configure workflow credentials | DevOps professional (S05, S03) | P1 | Partial: secrets are format-checked only |
| 3 | Onboard a repository to standard workflows | DevOps professional (S05) | P1 | Not documented; scoped workflow support unverified |
| 4 | Diagnose a failed workflow | DevOps professional (S05, S03) | P1 | Partial: errors are messages only, uncategorized |
| 5 | Run project quality checks | Software engineer (S02) | P2 | Planned |
| 6 | Release a reusable workflow | DevOps professional (S05) | P2 | Planned |
| 7 | Manage workflow runners | DevOps professional (S03, S05) | P2 | Partial: only `ubuntu-latest` with `python3` assumed |
| 8 | Consume a workflow update | Software engineer (S02) | P2 | Planned; needs versioning |
| 9 | Review workflow results | Software engineer (S02) | P3 | Gitea provides logs; guidance planned |
| 10 | Create a project workflow | Software engineer (S02) | P3 | Planned; needs MIL-003 |
| 11 | Build and publish an artifact | Software engineer (S02) | P3 | Planned; destination undecided |
| 12 | Publish a release | Software engineer (S02) | P3 | Planned; overlaps with use case 6 and 11 |

### UC candidate 1: Synchronize repository metadata (P1)

- **Actor:** DevOps professional. **Goal:** the GitHub mirror shows the Gitea description and topics.
- **Trigger:** push to `main`, manual dispatch, or daily at 03:17 UTC.
- **Preconditions:** both secrets set; at most one GitHub push mirror configured (none: the run is skipped successfully); runner available.
- **Success:** description and topics on GitHub equal those on Gitea.
- **Main flow:** the workflow validates the secrets, reads description and topics from Gitea, finds the GitHub mirror (if none, ends successfully without syncing), updates the description, replaces the topics.
- **Alternatives and failures:** missing or invalid secret: fail with a message; no GitHub mirror: successful run, nothing synced; several GitHub mirrors: fail; non-list mirror response: behavior undecided (MIL-001 task 1); Gitea or GitHub API error: fail with the HTTP code.
- **Dependencies:** none.

### UC candidate 2: Configure workflow credentials (P1)

- **Actor:** DevOps professional. **Goal:** least-privilege tokens that a workflow accepts.
- **Trigger:** onboarding a repository or rotating a token.
- **Preconditions:** access to Gitea and GitHub settings.
- **Success:** a workflow run passes credential checks with the documented minimum permissions.
- **Main flow:** create the tokens, store `TOKEN_FOR_GITEA` and `PAT_FOR_GITHUB`, run the workflow, read the validation result.
- **Alternatives and failures:** empty value, wrong or expired token (rejected with HTTP 401), missing permission: the check names the category without printing the secret.
- **Dependencies:** use case 1.

### UC candidate 3: Onboard a repository to standard workflows (P1)

- **Actor:** DevOps professional. **Goal:** a repository consumes the shared workflows.
- **Trigger:** a new or existing repository needs standard automation.
- **Preconditions:** Actions enabled; runner available; secrets possible to set.
- **Success:** the first run in the repository passes using only the guide.
- **Main flow:** choose scoped or copied delivery, set secrets, configure the push mirror, trigger a run.
- **Alternatives and failures:** scoped workflows unsupported: use a copied template; no runner: see use case 7.
- **Dependencies:** use cases 1 and 2; verification of scoped workflow support.

### UC candidate 4: Diagnose a failed workflow (P1)

- **Actor:** DevOps professional. **Goal:** find the cause of a failed run.
- **Trigger:** a failed or missing run.
- **Preconditions:** access to the run log.
- **Success:** the cause is placed in one category: configuration, credentials, permissions, API response or runner.
- **Main flow:** open the log, read the categorized message, look up the category in the guide, apply the fix, re-run.
- **Alternatives and failures:** no run starts: check runner and trigger; message uncategorized: raise as a defect.
- **Dependencies:** use cases 1 and 2.

### UC candidate 5: Run project quality checks (P2)

- **Actor:** software engineer. **Goal:** tests, lint, format and type checks run on every change.
- **Trigger:** pull request or push.
- **Preconditions:** shared workflow available; project onboarded.
- **Success:** a status check reports pass or fail.
- **Main flow:** the shared workflow detects inputs, runs the checks, reports the result.
- **Alternatives and failures:** a check fails: the log names tool, file and message; unsupported language: workflow fails with a clear message.
- **Dependencies:** use case 3; reusable workflow support.

### UC candidate 6: Release a reusable workflow (P2)

- **Actor:** DevOps professional. **Goal:** a validated, versioned workflow update that consumers can pin.
- **Trigger:** a workflow change is ready.
- **Preconditions:** validation checks exist; version scheme defined.
- **Success:** a tag and changelog entry exist and pinned consumers are unaffected.
- **Main flow:** run validation, update the changelog, tag, announce.
- **Alternatives and failures:** validation fails: no tag; breaking change: new major version.
- **Dependencies:** use case 1 (validation from MIL-001).

### UC candidate 7: Manage workflow runners (P2)

- **Actor:** DevOps professional (runner operator). **Goal:** workflows run on a supported runner.
- **Trigger:** a job waits, fails to start, or a new label is needed.
- **Preconditions:** access to the runner list.
- **Success:** a runner with the required label and tools is online.
- **Main flow:** compare the workflow's `runs-on` label with online runners, check prerequisites such as `python3`, fix or register a runner.
- **Alternatives and failures:** runner offline: restart or replace; label missing: add the label or change the workflow.
- **Dependencies:** use case 3.

### UC candidate 8: Consume a workflow update (P2)

- **Actor:** software engineer. **Goal:** adopt a new workflow version safely.
- **Trigger:** a new release or a changelog notice.
- **Preconditions:** releases are versioned and have a changelog.
- **Success:** the project uses the new version and its pipeline still passes.
- **Main flow:** read the changelog, change the pinned version in one branch, run, merge.
- **Alternatives and failures:** breaking change: follow upgrade notes; failure: roll back to the previous pin.
- **Dependencies:** use case 6.

### UC candidate 9: Review workflow results (P3)

- **Actor:** software engineer. **Goal:** understand a failed check and make it pass.
- **Trigger:** a failed status check on a pull request.
- **Preconditions:** a run exists.
- **Success:** the next run passes.
- **Main flow:** open the check, read the failing step, fix locally, push.
- **Alternatives and failures:** the cause is infrastructure, not code: hand over to use case 4.
- **Dependencies:** use case 5.

### UC candidate 10: Create a project workflow (P3)

- **Actor:** software engineer. **Goal:** compose shared workflows into a project pipeline.
- **Trigger:** a project needs build and delivery steps.
- **Preconditions:** shared workflows are documented with inputs.
- **Success:** the project workflow runs the chosen shared workflows in order.
- **Main flow:** pick workflows, set inputs, set triggers and permissions, test.
- **Alternatives and failures:** missing input: the workflow fails with the input name.
- **Dependencies:** use cases 5 and 8.

### UC candidate 11: Build and publish an artifact (P3)

- **Actor:** software engineer. **Goal:** a package or binary is built and published.
- **Trigger:** a tag or a manual run.
- **Preconditions:** destination decided; token with write access.
- **Success:** the artifact is available at the destination with a version.
- **Main flow:** build, test, package, publish, report the location.
- **Alternatives and failures:** publish denied: permission failure; version exists: fail without overwrite.
- **Dependencies:** use cases 5 and 6; destination decision (MIL-004 task 4).

### UC candidate 12: Publish a release (P3)

- **Actor:** software engineer. **Goal:** a release with validated version and notes.
- **Trigger:** a version tag.
- **Preconditions:** changelog entry exists.
- **Success:** a release page with notes from the changelog.
- **Main flow:** validate the version, build notes, create the release.
- **Alternatives and failures:** invalid version or missing notes: fail. This overlaps with use cases 6 and 11 and should be merged with one of them when the use cases are written.
- **Dependencies:** use cases 6 and 11.

---

[BC-001]: ./business-case.md
[SA-001]: ./stakeholder-analysis.md
[US-001]: ./user-stories.md
[ADR-0002]: ./adr/adr-0002-s01-approves-as-stand-in.md
[MIL-001]: ./milestones/mil-001-stabilise-metadata-sync.md
[MIL-002]: ./milestones/mil-002-onboarding-and-operations.md
[MIL-003]: ./milestones/mil-003-quality-checks.md
[MIL-004]: ./milestones/mil-004-versioned-release.md
[MIL-005]: ./milestones/mil-005-wiki-and-translations.md
[MIL-006]: ./milestones/mil-006-shared-wiki-publishing.md
[MIL-007]: ./milestones/mil-007-cpp-csharp-quality-checks.md
[MIL-008]: ./milestones/mil-008-wiki-reusable-workflow.md
[MIL-009]: ./milestones/mil-009-migrate-wiki-callers-and-remove-scoped-workflow.md
[MIL-010]: ./milestones/mil-010-code-metrics-badges.md
[MIL-011]: ./milestones/mil-011-code-metrics-default-tools-ref.md
[MIL-012]: ./milestones/mil-012-vpn-actions-for-deployment.md
[MIL-013]: ./milestones/mil-013-english-comments-check.md
[MIL-014]: ./milestones/mil-014-wiki-publishing-scoped-again.md
[MIL-015]: ./milestones/mil-015-rename-to-git-workflows.md
[MIL-016]: ./milestones/mil-016-semgrep-scoped-workflow.md
[RC-090]: ./sqa/reviews/rc-090-mil-016.md
[MIL-017]: ./milestones/mil-017-scoped-validation-workflow.md
[MIL-018]: ./milestones/mil-018-scoped-release-workflow.md
[MIL-019]: ./milestones/mil-019-scoped-milestone-sync.md
[MIL-020]: ./milestones/mil-020-release-on-changelog-change.md
[MIL-021]: ./milestones/mil-021-ci-and-cd-scoped-workflows.md
[MIL-022]: ./milestones/mil-022-token-for-github-repo.md
[MIL-023]: ./milestones/mil-023-repository-description-length.md
[MIL-024]: ./milestones/mil-024-no-changelog-nothing-to-release.md
[MIL-025]: ./milestones/mil-025-milestone-sync-framework-v0-28-0.md
[MIL-026]: ./milestones/mil-026-english-comments-in-ci.md
[MIL-027]: ./milestones/mil-027-wiki-footer.md
[MIL-028]: ./milestones/mil-028-csharp-tests-in-ci.md
[MIL-029]: ./milestones/mil-029-csharp-format-in-ci.md
[MIL-030]: ./milestones/mil-030-python-tests-in-ci.md
[MIL-031]: ./milestones/mil-031-cpp-tests-in-ci.md
[MIL-032]: ./milestones/mil-032-rust-tests-in-ci.md
[MIL-033]: ./milestones/mil-033-csharp-supply-chain-in-ci.md
[MIL-034]: ./milestones/mil-034-ci-result-of-a-released-commit.md
[MIL-035]: ./milestones/mil-035-remaining-descriptions.md
[MIL-036]: ./milestones/mil-036-action-versions.md
[MIL-038]: ./milestones/mil-038-supply-chain-target.md
[MIL-037]: ./milestones/mil-037-ci-runner-labels.md
[MIL-039]: ./milestones/mil-039-dotnet-sdk-security-patch.md
[MIL-040]: ./milestones/mil-040-devsecops-supply-chain-and-dry-run.md
[MIL-041]: ./milestones/mil-041-devsecops-framework-checks-job.md
[MIL-042]: ./milestones/mil-042-csharp-tests-wait-for-both-checks.md
[MIL-043]: ./milestones/mil-043-valgrind-in-cpp-tests.md
[MIL-044]: ./milestones/mil-044-detect-job-in-ci.md
[MIL-045]: ./milestones/mil-045-composite-action-trial.md
[MIL-046]: ./milestones/mil-046-sbom-shipped-projects.md
[MIL-047]: ./milestones/mil-047-sbom-subject-name.md
[RC-105]: ./sqa/reviews/rc-105-mil-020-pp-001.md
[RC-108]: ./sqa/reviews/rc-108-mil-018-window.md
[RC-112]: ./sqa/reviews/rc-112-mil-021-pp-001.md
[RC-096]: ./sqa/reviews/rc-096-mil-019-pp-001.md
[RC-118]: ./sqa/reviews/rc-118-mil-023-pp-001.md
[RC-125]: ./sqa/reviews/rc-125-mil-024-pp-001.md
[RC-128]: ./sqa/reviews/rc-128-mil-026-pp-001.md
[Milestone MIL-001]: https://git.tirsystem.com/TirSystem/github-action/milestone/18
[Milestone MIL-002]: https://git.tirsystem.com/TirSystem/github-action/milestone/19
[Milestone MIL-003]: https://git.tirsystem.com/TirSystem/github-action/milestone/20
[Milestone MIL-004]: https://git.tirsystem.com/TirSystem/github-action/milestone/21
[Milestone MIL-005]: https://git.tirsystem.com/TirSystem/github-action/milestone/93
[Milestone MIL-006]: https://git.tirsystem.com/TirSystem/github-action/milestone/94
[Milestone MIL-007]: https://git.tirsystem.com/TirSystem/github-action/milestone/95
[Milestone MIL-008]: https://git.tirsystem.com/TirSystem/github-action/milestone/152
[2e20d1e]: https://git.tirsystem.com/TirSystem/git-workflows/commit/2e20d1e6d6631d5f90653270e254c7e3bef1a8b3
[8c8683a]: https://git.tirsystem.com/TirSystem/git-workflows/commit/8c8683a2278f1a7d67e487286e00c27062a0c0ed
[ce69ebb]: https://git.tirsystem.com/TirSystem/git-workflows/commit/ce69ebb76599994a3c2581e22493210d5e3e066b
