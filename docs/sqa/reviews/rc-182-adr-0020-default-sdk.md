# Review of the amendment of ADR-0020: the default .NET SDK

## Metadata
| Key | Value |
| --- | --- |
| ID | RC-182 |
| CrossReference | [ADR-0020], [MIL-039], [ADR-0008] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-10 | Accepted | Jens Tirsvad Nielsen | S01 | Initial version | [6beb45d] |

---

## Artifact Under Review

- **Instance reviewed:** [ADR-0020], the amendment of 2026-12-10 ([MIL-039] task 2). It changes:
  - step 2 of the job `csharp-tests` (the default is 10.0.405);
  - a new amendment paragraph with decisions 1 to 3 and the trial;
  - one Positive and one Negative consequence;
  - two Affected Artifacts;
  - the Version History.
- **Checklist used:** [QC-ADR-001].
- **Scope:** delta re-review of ADR-0020, because the default SDK changes and a rule for later moves is
  added.
- **Language and domain:** n/a (technical type).
- **Language reviewer:** none.
- **Mode:** supervised. The AI wrote the amendment and prepared this evidence. S01 accepted the decisions
  with the plan of MIL-039 in chat on 2026-12-10, before the script changes (criterion 2 of MIL-039).
- **Review date:** 2026-12-10.

## Checklist Results

| # | Criterion | Status | Evidence/Notes |
| --- | --- | --- | --- |
| 1 | The ID matches the filename number and is unique and sequential | Pass | Unchanged: ADR-0020. |
| 2 | Context states the problem, the forces and the options evaluated | Pass | The amendment states the problem: the default SDK carries runtime 10.0.12, and four security releases came out since. It states the forces: a repository without a pin is exposed, a run must be repeatable, and a raised default can be Breaking. It names the options. |
| 3 | At least two options were considered | Pass | Three: move an exact pin by hand, take a channel or the latest patch at run time, or leave the default and ask each repository to pin its own SDK. |
| 4 | Decision is stated unhedged and matches an evaluated option | Pass | Decisions 1 to 3 state the first option, and the release type follows from decision 2 and the trial (Fixed). |
| 5 | Consequences list both Positive and Negative outcomes | Pass | Positive: the latest security release, with one exact SDK named in the log. Negative: the default goes out of date with every security release until it is moved, and a repository's own pin must be moved by that repository. |
| 6 | Quality-attribute impacts are named where the decision affects them | Pass | Two impacts are named. Security: the fixed CVEs and the exposure of a repository that pins an older SDK. Reliability: a run keeps its result, because the pin stays exact. |
| 7 | Affected Artifacts are listed as links, and each is also in CrossReference | Pass | [MIL-039] and [ADR-0008] added to both. |
| 8 | Status changes are new Version History rows with a Change summary and Commit link; retained rows are never rewritten | Pass | One new `Accepted` row (commit `pending` until the commit). The row of MIL-036 is now `Deprecated`. The row of 2026-12-05 was dropped with its link. |
| 11 | Status is one of the allowed values in every row | Pass | `Accepted` and `Deprecated` only. |
| 12 | A decision that affects security or a trust boundary names its consequences | Pass | The trust boundary is unchanged: same permissions, and the SDK comes from Microsoft's download site at an exact version. The amendment reduces the exposure to published runtime vulnerabilities. There is no Security Baseline or Threat Model yet, as the ADR already says. |

## Evidence Checked

- **Microsoft's release data.** `builds.dotnet.microsoft.com/dotnet/release-metadata/10.0/releases.json`,
  read on 2026-12-10:
  - SDK 10.0.401 belongs to runtime 10.0.12 (2026-09-08).
  - Runtimes 10.0.13 to 10.0.16 are security releases, with SDKs 10.0.402 to 10.0.405 and 44, 4, 16 and
    23 CVEs.
  - The latest SDK is 10.0.405 (2026-12-08).
- **[ADR-0008].** It chose an exact SDK version over a channel, so decision 1 keeps an exact pin.
- **`guides/release-process.md`.** "a raised default tool version … that can turn a green consumer red" is
  Breaking. Decision 2 makes that question a trial of the repositories.
- **The trial of MIL-039 task 1.** Run on 2026-12-10, through the Gitea API and Docker:
  - six organisations scanned, 138 active repositories, five of them C#;
  - four pin their own SDK in `global.json`;
  - `vl-staal/chimney-wise-excel` uses the default. On a read-only copy of its `main` (`b1c9ee2`), the
    images `sdk:10.0.405` and `sdk:10.0.401` give the same restore, format, test and vulnerable-package
    results;
  - the job's `choose_target` already stops there with "no single solution or project to test";
  - no repository calls `quality-checks-csharp.yml`.

## Findings

| # | Finding | Severity | Status |
| --- | --- | --- | --- |
| F1 | Two repositories pin an SDK without the latest security release: `sports-club-management` 10.0.401 and `website-shop-tirsystem-com` 10.0.404. The amendment does not move them, by decision 3. | Medium | Open; each repository owner moves its pin. S01 has asked that `sports-club-management` not be changed from this project |
| F2 | `vl-staal/chimney-wise-excel`, the only repository on the default, has never run the C# jobs and will be red on the target choice, whatever the SDK. | Low | Open; outside MIL-039: that repository adds `.csharp-tests-project` or a solution |
| F3 | Nothing tells this project when a new security release of .NET comes out; the move is by hand (Negative consequence). | Low | Accepted; an automatic check is out of scope of MIL-039 |
| F4 | `whats-next/documents` could not be scanned (its tree gave 404). | Info | It has no C# project that the jobs could find either |

## Overall Verdict

Go. All mandatory criteria pass and there is no blocking finding. The script may change (MIL-039 task 3),
and the changelog entry is Fixed.

## Action Items

| Action | Owner | Due |
| --- | --- | --- |
| Move the `global.json` pin of `website-shop-tirsystem-com` to 10.0.405 | S01 | 2026-12-17 |
| Decide whether `sports-club-management` moves its pin | S01 | 2026-12-17 |

---

[ADR-0020]: ../../adr/adr-0020-csharp-tests-in-ci.md
[MIL-039]: ../../milestones/mil-039-dotnet-sdk-security-patch.md
[ADR-0008]: ../../adr/adr-0008-cpp-csharp-quality-check-contract.md
[QC-ADR-001]: ../../../framework/qc/artifacts/qc-adr.md
[6beb45d]: https://git.tirsystem.com/TirSystem/git-workflows/commit/6beb45deac70626455e7dc7fb3e359ebf5c4e003
