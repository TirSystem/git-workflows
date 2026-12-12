"""Publish the pages of a folder to the Gitea wiki of the repository.

Run by the job `publish-wiki` of .gitea/scoped_workflows/cd.yml, which runs in every
repository of the organization (ADR-0013, ADR-0019). A repository opts in by having the docs/wiki
folder; the workflow sets WIKI_PRUNE. It reads its settings from the
environment:

    GITEA_API_URL        Gitea API base, for example https://host/api/v1
    SOURCE_REPOSITORY    owner/repo of the repository whose wiki is written
    WIKI_CREDENTIALS     the Gitea token, as clear text (TOKEN_FOR_GITEA_WIKI)
    WIKI_DIR             directory with the pages (default: docs/wiki)
    WIKI_PRUNE           true or false, required: delete pages that are not in
                         the folder

A folder without _Footer.md gets the default footer as the page _Footer (ADR-0013,
MIL-027); a folder with its own _Footer.md keeps it.

Every failure is printed as ``ERROR: [category] message`` with the categories
configuration, credentials, permissions and api; no secret value is printed.

WIKI_DRY_RUN=true reads the wiki, prints what would change and writes nothing (MIL-040).
"""

import base64
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

PAGE_LIMIT = 50
REQUEST_TIMEOUT_SECONDS = 30
COMMIT_MESSAGE = "Publish wiki from the repository"
DEFAULT_WIKI_DIR = "docs/wiki"
# Gitea shows this page below every page of a wiki. The text is S01's, used byte for byte.
FOOTER_PAGE = "_Footer"
DEFAULT_FOOTER = """---

<p align="center">
  <sub>Created with the <a href="https://git.tirsystem.com/TirSystem/sqa-qc-framework">SQA and QC Framework</a> by TirSystem • <a href="https://git.tirsystem.com/TirSystem/sqa-qc-checklists">Repository on Gitea</a></sub>
</p>
""".encode("utf-8")


class WorkflowError(RuntimeError):
    """A failure with a category.

    configuration: a secret, a setting or the wiki source is missing or malformed.
    credentials:   Gitea rejected the token (HTTP 401).
    permissions:   the token is valid but not allowed (HTTP 403).
    api:           any other API or network failure.
    """

    def __init__(self, category, message):
        super().__init__(f"[{category}] {message}")
        self.category = category
        self.detail = message


def request_json(url, method="GET", headers=None, body=None):
    request = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8") if body is not None else None,
        headers=headers or {},
        method=method,
    )
    try:
        with urllib.request.urlopen(
            request, timeout=REQUEST_TIMEOUT_SECONDS
        ) as response:
            content = response.read()
            return json.loads(content) if content else None
    except urllib.error.HTTPError as error:
        detail = f"Gitea API request failed with HTTP {error.code} ({error.reason})"
        if error.code == 401:
            raise WorkflowError(
                "credentials", f"{detail}. The token was rejected."
            ) from None
        if error.code == 403:
            raise WorkflowError(
                "permissions", f"{detail}. The token lacks a required permission."
            ) from None
        if error.code == 404:
            raise WorkflowError(
                "configuration",
                f"{detail}. The repository or page was not found, or the token "
                "cannot see it.",
            ) from None
        raise WorkflowError("api", detail) from None
    except (urllib.error.URLError, TimeoutError) as error:
        raise WorkflowError("api", f"Gitea API is unreachable ({error}).") from None


def parse_prune_setting(text):
    """Return the boolean of the WIKI_PRUNE input: true or false, nothing else."""
    word = (text or "").strip().lower()
    if word in ("true", "false"):
        return word == "true"
    raise WorkflowError(
        "configuration",
        f"The prune input must be 'true' or 'false', not '{(text or '').strip()}'.",
    )


def parse_dry_run_setting(text):
    """Return the boolean of WIKI_DRY_RUN: unset or empty is false."""
    word = (text or "").strip().lower()
    if word in ("", "true", "false"):
        return word == "true"
    raise WorkflowError(
        "configuration",
        f"WIKI_DRY_RUN must be 'true' or 'false', not '{(text or '').strip()}'.",
    )


def parse_gitea_token(raw_token):
    token = (raw_token or "").strip()
    if not token:
        raise WorkflowError(
            "configuration",
            "TOKEN_FOR_GITEA_WIKI is missing or empty. Store it as a secret of "
            "the organization of this repository.",
        )
    return token


def describe_token(token):
    """Describe the shape of a token without revealing any of its characters."""
    facts = [f"{len(token)} characters"]
    if re.fullmatch(r"[0-9a-f]{40}", token):
        facts.append("looks like a Gitea token (40 hexadecimal characters)")
        return ", ".join(facts)
    facts.append("a Gitea token has 40 hexadecimal characters")
    if set(token) <= {"*", "x", "X", "•"}:
        facts.append("only mask characters: the masked text was stored")
    if "=" in token:
        facts.append("contains '=': the secret name may be part of the value")
    if re.search(r"[\"'`]", token):
        facts.append("contains a quote character")
    if re.search(r"\s", token):
        facts.append("contains whitespace")
    return ", ".join(facts)


def split_repository(full_name):
    owner, separator, repo = (full_name or "").partition("/")
    if not separator or not owner or not repo:
        raise WorkflowError(
            "configuration", "Could not determine the Gitea repository."
        )
    return owner, repo


def page_key(title):
    """Return the identity of a page: Gitea stores a space as a hyphen.

    The page "Home da" is the file Home-da.md and its address is Home-da, so
    both spellings must name the same page.
    """
    return str(title).replace(" ", "-")


def page_title(key):
    """Return the title to send to Gitea for a page key.

    A hyphen in a title is a literal hyphen to Gitea, which then stores the page
    as Home-da.-.md and addresses it as Home%2Dda, so a link to Home-da finds
    nothing. A space is stored as a hyphen (Home-da.md) and addressed as Home-da.
    """
    return key.replace("-", " ")


def read_pages(wiki_dir):
    """Return {page key: content} for every Markdown file in wiki_dir."""
    pages = {}
    for path in sorted(wiki_dir.glob("*.md")):
        key = page_key(path.stem)
        if key in pages:
            raise WorkflowError(
                "configuration",
                f"Two files in {wiki_dir} name the wiki page {key}; a space and "
                "a hyphen are the same in a page name.",
            )
        pages[key] = path.read_bytes()
    if not pages:
        # Publishing an empty directory would delete the whole wiki.
        message = f"The wiki source directory {wiki_dir} has no Markdown pages."
        nested = sorted(
            p.parent.relative_to(wiki_dir).as_posix() for p in wiki_dir.rglob("*.md")
        )
        if nested:
            message += (
                f" Pages were found only in subfolders ({', '.join(sorted(set(nested)))}); "
                "the wiki must be flat: move them directly into the directory, "
                "for example Home.md, not en/Home.md."
            )
        raise WorkflowError("configuration", message)
    return pages


def with_default_footer(pages):
    """Return the pages with the default footer added where the folder has no _Footer.md."""
    return {FOOTER_PAGE: DEFAULT_FOOTER, **pages}


def list_wiki_titles(wiki_url, headers, send):
    """Return the keys of the pages that exist in the wiki.

    The key is the address Gitea reports (sub_url), or the title with its
    spaces replaced by hyphens.

    Gitea answers 404 for a wiki that has never been written to; that is an
    empty wiki, not a failure.
    """
    titles = set()
    page = 1
    while True:
        url = f"{wiki_url}/pages?page={page}&limit={PAGE_LIMIT}"
        try:
            batch = send(url, headers=headers)
        except WorkflowError as error:
            if error.category == "configuration" and page == 1:
                return titles
            raise
        if not isinstance(batch, list):
            raise WorkflowError("api", "Gitea returned an invalid wiki page list.")
        titles.update(
            urllib.parse.unquote(str(item.get("sub_url") or ""))
            or page_key(item.get("title", ""))
            for item in batch
        )
        if len(batch) < PAGE_LIMIT:
            return titles
        page += 1


def read_wiki_page(wiki_url, title, headers, send):
    quoted = urllib.parse.quote(title, safe="")
    page = send(f"{wiki_url}/page/{quoted}", headers=headers)
    return base64.b64decode((page or {}).get("content_base64", ""))


def publish(pages, wiki_url, headers, send, prune, dry_run=False):
    """Create and update the pages; delete the others only when prune is set.

    Returns the titles created, updated and deleted, and the titles that were
    left in the wiki because pruning is off. With dry_run set it reads the wiki
    and returns the same lists, and writes nothing.
    """
    existing = list_wiki_titles(wiki_url, headers, send)
    current = {
        title: read_wiki_page(wiki_url, title, headers, send)
        for title in sorted(existing & pages.keys())
    }

    result = {"created": [], "updated": [], "deleted": [], "kept": []}
    for title, content in pages.items():
        body = {
            "title": page_title(title),
            "content_base64": base64.b64encode(content).decode("ascii"),
            "message": COMMIT_MESSAGE,
        }
        if title not in existing:
            if not dry_run:
                send(f"{wiki_url}/new", method="POST", headers=headers, body=body)
            result["created"].append(title)
        elif current[title] != content:
            quoted = urllib.parse.quote(title, safe="")
            if not dry_run:
                send(
                    f"{wiki_url}/page/{quoted}",
                    method="PATCH",
                    headers=headers,
                    body=body,
                )
            result["updated"].append(title)

    for title in sorted(existing - pages.keys()):
        if not prune:
            result["kept"].append(title)
            continue
        quoted = urllib.parse.quote(title, safe="")
        if not dry_run:
            send(f"{wiki_url}/page/{quoted}", method="DELETE", headers=headers)
        result["deleted"].append(title)
    return result


def main():
    wiki_dir = Path(os.environ.get("WIKI_DIR", DEFAULT_WIKI_DIR))
    owner, repo = split_repository(os.environ.get("SOURCE_REPOSITORY"))

    prune = parse_prune_setting(os.environ.get("WIKI_PRUNE"))
    dry_run = parse_dry_run_setting(os.environ.get("WIKI_DRY_RUN"))
    if not wiki_dir.is_dir():
        raise WorkflowError(
            "configuration",
            f"The wiki folder {wiki_dir} does not exist in {owner}/{repo}; "
            "create the folder with the pages, or set WIKI_DIR to it.",
        )

    # added after read_pages, so a folder without a page of its own still publishes nothing
    pages = with_default_footer(read_pages(wiki_dir))
    token = parse_gitea_token(os.environ.get("WIKI_CREDENTIALS"))

    api_url = os.environ["GITEA_API_URL"].rstrip("/")
    repository_url = (
        f"{api_url}/repos/{urllib.parse.quote(owner, safe='')}/"
        f"{urllib.parse.quote(repo, safe='')}"
    )
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/json",
        "Content-Type": "application/json",
    }

    try:
        repository = request_json(repository_url, headers=headers)
        if isinstance(repository, dict) and repository.get("has_wiki") is False:
            raise WorkflowError(
                "configuration",
                f"The wiki is not enabled on {owner}/{repo}. Enable it in the "
                "repository settings.",
            )
        print("Preflight passed: Gitea accepted the token and the wiki is enabled.")

        result = publish(
            pages, f"{repository_url}/wiki", headers, request_json, prune, dry_run
        )
    except WorkflowError as error:
        if error.category == "credentials":
            raise WorkflowError(
                "credentials", f"{error.detail} Token shape: {describe_token(token)}."
            ) from None
        raise

    if dry_run:
        for change in ("created", "updated", "deleted"):
            for title in result[change]:
                print(f"Dry run: would be {change}: {page_title(title)}")
        print(
            f"Dry run: nothing was written to the wiki of {owner}/{repo}: "
            f"{len(result['created'])} to create, {len(result['updated'])} to update, "
            f"{len(result['deleted'])} to delete."
        )
        return 0
    print(
        f"Published {len(pages)} page(s) to the wiki of {owner}/{repo}: "
        f"{len(result['created'])} created, {len(result['updated'])} updated, "
        f"{len(result['deleted'])} deleted."
    )
    if result["kept"]:
        print(
            f"{len(result['kept'])} page(s) are in the wiki but not in "
            f"{wiki_dir}/ and were kept; set the prune input to true to delete them."
        )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except WorkflowError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
