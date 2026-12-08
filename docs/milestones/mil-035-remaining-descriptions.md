# The remaining long descriptions are corrected

## Metadata
| Key | Value |
| --- | --- |
| ID | MIL-035 |
| CrossReference | [BC-001], [US-001], [MIL-023], [MIL-024], [RC-174] |

## Version History
| Date | Status | Author | Reviewer | Change | Commit |
| --- | --- | --- | --- | --- | --- |
| 2026-12-08 | Deprecated | Jens Tirsvad Nielsen | S01 | Initial version; accepted by S01 in chat on 2026-12-08; Go in RC-173 | [fbf7fcd] |
| 2026-12-08 | Accepted | Jens Tirsvad Nielsen | AI as stand-in for S01 | Evidence of tasks 1 to 4; Go in RC-174 | [ee4d0c8] |

---

## Purpose

Decide that no public repository of the organisations measured in issue 380 still serves a meta
description that search engines flag. [MIL-023] added the rule, the warning and the guides, and left
the correction of the descriptions themselves out. Measured again on 2026-12-08:

| Finding | Count |
| --- | --- |
| Repositories of `Tirsvad-Udemy-100-days-of-code` whose Gitea description is too long for the GitHub releases page | 25 |
| Repositories of the same organisation whose Gitea description fits, while GitHub still has an older, too long text | 11 |
| `TirSystem/schema-json`: no description, so Gitea serves 11 characters | 1 |

## Deliverable

New descriptions on Gitea for the 25 repositories and `TirSystem/schema-json`, the texts of the 36
repositories copied to their GitHub mirrors, both hosts read back, and an issue in
`TirSystem/repo-foundry` that asks it to validate a description before it creates a repository.

Not in this milestone: any change to a file of a repository, `MikeMike/clothes-shop` (another
owner; reported to S01), `sports-club-management`, repositories that exist only on GitHub (their
short texts get the owner and name added and are inside the limit), an override of the Gitea page
template, and a new check.

## Go / No-Go Criteria

| # | Criterion (objectively checkable) | Go | No-Go |
| --- | --- | --- | --- |
| 1 | The 25 Gitea descriptions are the texts of this milestone, and only the description of a repository changed | Read back through the API | Another text, or another setting changed |
| 2 | `TirSystem/schema-json` has the text of this milestone | Read back through the API | No description |
| 3 | The GitHub description of each of the 36 repositories equals the Gitea one | Both hosts read back and are equal | A GitHub text is old, or a repository is left out without its reason recorded |
| 4 | No public repository of `TirSystem`, `Tirsvad` or `Tirsvad-Udemy-100-days-of-code` serves a meta description outside 25 to 160 characters on either host, except those recorded under criterion 3 | The measurement is run again and its result is written here | A repository outside the limit with no reason recorded |
| 5 | Copying releases nothing and creates no milestone or issue | The runs started are read back: no new tag or release, and the milestone sync is a dry run | A tag, release, milestone or issue appears |
| 6 | `TirSystem/repo-foundry` has an issue that states the length rule | Read back from the host | No issue, and no existing one that covers it |

## Dependencies

| Depends on | Reason |
| --- | --- |
| [MIL-023] | The length rule and the way an edit reaches GitHub (a push to `main` or a manual start of `CD`) |
| [MIL-024] | A manual start of `CD` in a repository without a changelog ends the release job green |
| S01 | Accepts the texts, and allows `TOKEN_FOR_GITEA_REPO` to be used to edit descriptions, start `CD` by hand and open the issue; the token has admin access to these repositories, and the use is beyond push, pull request and merge |

## Traceability

| Business Case objective / KPI / user story | Reference |
| --- | --- |
| O1 (the metadata sync stays correct: the mirror shows the Gitea description) | [BC-001] |
| The mirror shows the Gitea metadata (US-001.01) and a too long description is corrected (US-001.27) | [US-001] |

## Ownership

| Role | Stakeholder ID (SA) |
| --- | --- |
| Owner | S05 |
| Approving reviewer | S01 |

## Target Date

2026-12-11 — proposed by the author; inside the plan window (last decision date 2026-12-26), and the
Business Case sets no deadline.

## Tasks

| # | Task | Summary | Needs its own Use Case/User Story? | Reference |
| --- | --- | --- | --- | --- |
| 1 | Correct the 25 long descriptions and describe schema-json | Set on Gitea the texts of "New descriptions" below, the description only, and read them back (criteria 1 and 2). | No | [US-001] |
| 2 | Copy the descriptions to GitHub | Start `CD` by hand, with the milestone sync as a dry run, in the 36 repositories and in `schema-json` where it has a mirror: one repository first, then the rest. A repository with a `CHANGELOG.md` is looked at first, so a start releases nothing. A repository whose `CI` is red is reported, not fixed. | No | [US-001] |
| 3 | Read both hosts back | Compare the Gitea and GitHub descriptions, run the measurement again and write the result here (criteria 3 to 5). | No | |
| 4 | Ask repo-foundry to validate the description | Open an issue in `TirSystem/repo-foundry` with the length rule and why, unless one exists (criterion 6). | No | |
| 5 | Close issue 380 | Close it with the result; what Bing reports after its next crawl is checked by S01 and recorded as an action item of the review. | No | |

## Evidence of tasks 1 to 4

Read on 2026-12-08.

| Criterion | Evidence |
| --- | --- |
| 1 and 2 | The 26 descriptions were set through the API, the `description` field only, and each read back: the text is the planned one, and website, visibility, default branch and the enabled features are unchanged |
| 3 | The Gitea and GitHub descriptions of all 36 repositories are equal. `schema-json` has no push mirror |
| 4 | 130 public repositories on Gitea: one serves fewer than 25 characters, `MikeMike/clothes-shop`, which is out of scope. No repository of `TirSystem`, `Tirsvad` or `Tirsvad-Udemy-100-days-of-code` is over the limit of the GitHub releases page. Read on `003-treasure-island` and `089-assignment-todo-list`: 126 and 139 characters, 137 and 150 on releases |
| 5 | The tags, releases and milestones of each repository were counted before and after the 38 runs that were compared: no change. Every start passed the milestone sync as a dry run |
| 6 | `TirSystem/repo-foundry` had no such issue; issue 354 was opened |

The starts were made with `POST /repos/{owner}/{repo}/actions/workflows/cd.yml/dispatches` and the
query `scoped_workflow_source_repo_id` of this repository; without it the answer is 404 for a
scoped workflow. A start also publishes the wiki of a repository that has `docs/wiki/`.

Runs failed on the way, each in a job on the PC runner `tirsystem-runner-pc-light`: it could not
reach `github.com` to fetch `actions/checkout`, and its log shows timeouts against
`git.tirsystem.com`. Upgrading both PC runners from `gitea/runner` 6.0.1 to 6.2.0, which S01 asked
for in chat, did not end the failures. The last 12 repositories were copied with that runner
stopped, with no failure. Stopping and restarting the runners cut off runs of
`TirSystem/repo-foundry` (12663, 12667, 12668, 12699) and `TirSystem/website-shop-tirsystem-com`
(12666).

## New descriptions

For `TirSystem/schema-json`: `JSON Schemas of TirSystem repositories, readable by editors and tools even when the code is private.`

For `Tirsvad-Udemy-100-days-of-code`:

| Repository | New description |
| --- | --- |
| 003-treasure-island | Day 3 of 100 Days of Code: choose-your-own-adventure text game in Python. |
| 004-rock-paper-scissors-game | Day 4 of 100 Days of Code: Rock, Paper, Scissors against the computer in Python. |
| 005-py-password-generator | Day 5 of 100 Days of Code: random password generator in Python. |
| 006-a-robot-in-reeborg-s-world | Day 6 of 100 Days of Code: guide a robot through a maze in Reeborg's world. |
| 009-the-secret-auction-program | Day 9 of 100 Days of Code: blind auction command-line program in Python. |
| 012-guess-the-number | Day 12 of 100 Days of Code: guess a number from 1 to 100, on easy or hard. |
| 013-debugging | Day 13 of 100 Days of Code: Python debugging exercises, from reproducing a bug to the debugger. |
| 014-higher-lower | Day 14 of 100 Days of Code: guess which Instagram account has more followers. |
| 016-pretty-table | Day 16 of 100 Days of Code: a Pokemon type table printed with the PrettyTable package. |
| 017-followers | Day 17 of 100 Days of Code: define and use a Python class with follower counters. |
| 018-turtle | Day 18 of 100 Days of Code: turtle graphics shapes, random walk and spirograph. |
| 024-mail-merge | Day 24 of 100 Days of Code: personalised letters from a template and a list of names. |
| 027-mile2km-converter | Day 27 of 100 Days of Code: miles to kilometres converter with a Tkinter GUI. |
| 034-quizzler | Day 34 of 100 Days of Code: True/False quiz app with Tkinter and the Open Trivia API. |
| 035-rain-alert | Day 35 of 100 Days of Code: daily WhatsApp alert when rain is expected, with Twilio. |
| 039-personal-flight-club | Day 39 of 100 Days of Code: find cheap flights and send WhatsApp alerts. |
| 042-web-birthday-invitation | Day 42 of 100 Days of Code: retro 90s birthday invitation in HTML and CSS. |
| 043-web-colour-vocab | Day 43 of 100 Days of Code: Spanish colour vocabulary flashcards in HTML and CSS. |
| 045-scrape-movies | Day 45 of 100 Days of Code: scrape Hacker News and top movies with BeautifulSoup. |
| 056-name-card | Day 56 of 100 Days of Code: personal name card website served with Flask. |
| 064-top-movies | Day 64 of 100 Days of Code: Flask website that ranks your favourite movies, with TMDB search. |
| 071-blog-for-deployment | Day 71 of 100 Days of Code: a Flask blog prepared for deployment with Docker. |
| 073-data-visualisation-programming-languages | Day 73: chart programming language popularity with pandas. |
| 083-assignment-website-portfolio | Day 83 of 100 Days of Code: static portfolio site generator in Python. |
| 100-assignment-analyse-deaths-involving-police-in-the-united-states | Day 100: analyse US police-involved deaths. |

These only need the copy of task 2: 010-calc, 015-coffee-machine, 088-assignment-cafe-and-wifi-website, 089-assignment-todo-list, 090-assignment-disappearing-text-writing-app, 091-assignment-convert-pdf-to-audiobook, 092-assignment-image-colour-palette-generator, 093-assignment-custom-web-scraper, 094-assignment-automate-the-google-dinosaur-game, 096-assignment-custom-api-based-website, 097-assignment-an-online-shop.

---

[BC-001]: ../business-case.md
[US-001]: ../user-stories.md
[MIL-023]: ./mil-023-repository-description-length.md
[MIL-024]: ./mil-024-no-changelog-nothing-to-release.md
[fbf7fcd]: https://git.tirsystem.com/TirSystem/git-workflows/commit/fbf7fcd833b4236547799eadfe384f886be03545
[RC-174]: ../sqa/reviews/rc-174-mil-035-evidence.md
[ee4d0c8]: https://git.tirsystem.com/TirSystem/git-workflows/commit/ee4d0c8c2b8997ace4325bd4043143a8ae08a998
