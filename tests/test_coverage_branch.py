"""Offline tests for tools/coverage_branch.py (MIL-030 task 3).

The publish runs against real git repositories in tmp_path, with a bare repository on disk as
`origin`; a fake runner wraps the real one to make another job publish between this job's
fetch and its push, or to reject every push. No host is contacted.
"""

import shutil
import subprocess
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

import pytest
from workflow_source import REPO_ROOT, load_script

shared = load_script(REPO_ROOT / "tools" / "coverage_branch.py", "coverage_branch")
GIT = shutil.which("git")

pytestmark = pytest.mark.skipif(GIT is None, reason="git is needed for the publish")

REPORT = (
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<coverage line-rate="0.5" branch-rate="1" version="1.9" timestamp="0" '
    'lines-covered="1" lines-valid="2">\n'
    "  <packages>\n"
    '    <package name="calc" line-rate="0.5">\n'
    "      <classes>\n"
    '        <class name="calc" filename="calc/__init__.py" line-rate="0.5">\n'
    '          <lines><line number="1" hits="1" /><line number="2" hits="0" /></lines>\n'
    "        </class>\n"
    "      </classes>\n"
    "    </package>\n"
    "  </packages>\n"
    "</coverage>\n"
)

ROOT = shared.CoverageTarget(
    language="C#",
    folder="",
    tag="[csharp-tests]",
    author="csharp-coverage",
    package_label="Assembly",
)
PYTHON = shared.CoverageTarget(
    language="Python",
    folder="python",
    tag="[python-tests]",
    author="python-coverage",
    package_label="Package",
)
CSHARP_FILES = {
    "coverage.xml": "<coverage/>\n",
    "coverage.md": "# C# coverage\n",
    "coverage.svg": "<svg>csharp</svg>\n",
}
RUST_FILES = {
    "rust/coverage.xml": "<coverage/>\n",
    "rust/coverage.md": "# Rust coverage\n",
    "rust/coverage.svg": "<svg>rust</svg>\n",
}

Wrapper = Callable[..., object]


def git(*args: str, cwd: Path) -> str:
    result = subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=cwd, text=True, capture_output=True, check=True,
    )  # fmt: skip
    return result.stdout.strip()


def write(root: Path, name: str, text: str) -> Path:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def track(root: Path, files: Mapping[str, str]) -> None:
    for name, text in files.items():
        write(root, name, text)
    git("add", "--", *files, cwd=root)


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("COVERAGE_BRANCH", raising=False)
    monkeypatch.delenv("CSHARP_COVERAGE_DIR", raising=False)


@pytest.fixture()
def remote(tmp_path: Path) -> Path:
    path = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", str(path)], check=True)
    return path


@pytest.fixture()
def checkout(tmp_path: Path, remote: Path) -> Path:
    """A repository with one commit on main, pushed to origin."""
    path = tmp_path / "repo"
    path.mkdir()
    git("init", "-q", "-b", "main", cwd=path)
    track(path, {"README.md": "hello\n", "python/app.py": "print(1)\n"})
    git("commit", "-q", "-m", "first", cwd=path)
    git("remote", "add", "origin", str(remote), cwd=path)
    git("push", "-q", "origin", "main", cwd=path)
    return path


@pytest.fixture()
def source(tmp_path: Path) -> Path:
    """The three coverage files of this job, as its test step wrote them."""
    files = tmp_path / "coverage-files"
    write(files, "coverage.xml", REPORT)
    write(files, "coverage.md", "# Python coverage\n")
    write(files, "coverage.svg", "<svg>python</svg>\n")
    return files


def remote_files(remote: Path, branch: str = "coverage") -> list[str]:
    return sorted(
        git(
            "--git-dir", str(remote), "ls-tree", "-r", "--name-only", branch, cwd=remote
        ).split()
    )


def remote_show(remote: Path, path: str, branch: str = "coverage") -> str:
    return git("--git-dir", str(remote), "show", f"{branch}:{path}", cwd=remote)


def remote_head(remote: Path, branch: str = "coverage") -> str:
    result = subprocess.run(
        ["git", "--git-dir", str(remote), "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}"],
        text=True, capture_output=True, check=False,
    )  # fmt: skip
    return result.stdout.strip()


def commit_count(remote: Path, branch: str = "coverage") -> int:
    return int(git("--git-dir", str(remote), "rev-list", "--count", branch, cwd=remote))


def worktrees(repo: Path) -> int:
    return git("worktree", "list", "--porcelain", cwd=repo).count("worktree ")


def push_branch(
    tmp_path: Path, remote: Path, files: Mapping[str, str], branch: str = "coverage"
) -> None:
    """Push a commit to the branch from another clone, as another job would."""
    other = tmp_path / f"other-{len(list(tmp_path.glob('other-*')))}"
    git("clone", "-q", str(remote), str(other), cwd=tmp_path)
    if remote_head(remote, branch):
        git("checkout", "-q", branch, cwd=other)
    else:
        git("checkout", "-q", "--orphan", branch, cwd=other)
        git("rm", "-rfq", "--ignore-unmatch", ".", cwd=other)
    track(other, files)
    git("commit", "-q", "-m", "other", cwd=other)
    git("push", "-q", "origin", f"HEAD:refs/heads/{branch}", cwd=other)


def racing_runner(
    tmp_path: Path, remote: Path, races: Sequence[Mapping[str, str]], pushes: list[int]
) -> Wrapper:
    """A runner under which another job publishes before each of this job's first pushes."""

    def run(command: Sequence[str], **options: object) -> object:
        if "push" in command:
            if len(pushes) < len(races):
                push_branch(tmp_path, remote, races[len(pushes)])
            pushes.append(1)
        return shared.run_command(command, **options)

    return run


def publish(
    checkout: Path,
    source: Path,
    target: object = PYTHON,
    runner: Wrapper | None = None,
    attempts: int = shared.DEFAULT_PUSH_ATTEMPTS,
) -> int:
    result = shared.publish(
        runner or shared.run_command, checkout, source, target, attempts=attempts
    )
    assert isinstance(result, int)
    return result


class TestCoverageTarget:
    def test_the_commit_message_and_paths_follow_the_language_and_folder(self) -> None:
        assert PYTHON.commit_message == "Update the Python coverage [skip ci]"
        assert ROOT.commit_message == "Update the C# coverage [skip ci]"
        assert PYTHON.paths == (
            "python/coverage.xml",
            "python/coverage.md",
            "python/coverage.svg",
        )
        assert ROOT.paths == ("coverage.xml", "coverage.md", "coverage.svg")
        assert PYTHON.email == "python-coverage@invalid"

    @pytest.mark.parametrize(
        "folder", ["Python", "a/b", "..", ".", "-x", "py thon", "/python"]
    )
    def test_a_folder_that_is_not_one_lower_case_name_is_refused(
        self, folder: str
    ) -> None:
        with pytest.raises(ValueError, match="one lower-case name"):
            shared.CoverageTarget("X", folder, "[x]", "x-coverage", "Package")

    @pytest.mark.parametrize(
        ("path", "allowed"),
        [
            ("coverage.xml", True),
            ("python/coverage.md", True),
            ("cpp/coverage.svg", True),
            ("notes.txt", False),
            ("python/notes.txt", False),
            ("a/b/coverage.xml", False),
            ("Python/coverage.xml", False),
        ],
    )
    def test_only_coverage_files_in_the_root_or_one_folder_belong_on_the_branch(
        self, path: str, allowed: bool
    ) -> None:
        assert shared.is_coverage_path(path) is allowed


class TestSummary:
    def test_the_heading_and_first_column_follow_the_target(
        self, tmp_path: Path
    ) -> None:
        report = write(
            tmp_path, "raw.xml", REPORT.replace('timestamp="0"', 'timestamp="9"')
        )
        coverage = shared.write_coverage_files(report, tmp_path / "out", PYTHON)
        summary = (tmp_path / "out" / "coverage.md").read_text(encoding="utf-8")
        assert summary.startswith("# Python coverage\n")
        assert "| Package | Lines covered | Lines valid | Coverage |" in summary
        assert "| calc | 1 | 2 | 50% |" in summary
        assert coverage.percent == 50
        assert (tmp_path / "out" / "coverage.xml").read_text(encoding="utf-8") == REPORT


class TestPublishFolders:
    def test_a_new_branch_gets_the_files_in_the_folder_only(
        self,
        checkout: Path,
        source: Path,
        remote: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        assert publish(checkout, source) == 0
        assert remote_files(remote) == sorted(PYTHON.paths)
        author = git(
            "--git-dir", str(remote), "log", "-1", "--format=%an <%ae>|%s", "coverage",
            cwd=remote,
        )  # fmt: skip
        assert author == (
            "python-coverage <python-coverage@invalid>|Update the Python coverage [skip ci]"
        )
        assert (
            "::notice::[python-tests] published the coverage to the branch coverage."
            in capsys.readouterr().out
        )
        assert worktrees(checkout) == 1

    def test_a_folder_publish_keeps_the_root_files_and_other_folders(
        self, checkout: Path, source: Path, remote: Path, tmp_path: Path
    ) -> None:
        push_branch(tmp_path, remote, {**CSHARP_FILES, **RUST_FILES})
        assert publish(checkout, source) == 0
        assert remote_files(remote) == sorted(
            [*CSHARP_FILES, *RUST_FILES, *PYTHON.paths]
        )
        for path, text in {**CSHARP_FILES, **RUST_FILES}.items():
            assert remote_show(remote, path) == text.strip()
        assert remote_show(remote, "python/coverage.svg") == "<svg>python</svg>"

    def test_a_root_publish_keeps_the_language_folders(
        self, checkout: Path, source: Path, remote: Path, tmp_path: Path
    ) -> None:
        push_branch(tmp_path, remote, {**CSHARP_FILES, **RUST_FILES})
        assert publish(checkout, source, ROOT) == 0
        assert remote_files(remote) == sorted([*CSHARP_FILES, *RUST_FILES])
        assert remote_show(remote, "coverage.svg") == "<svg>python</svg>"
        for path, text in RUST_FILES.items():
            assert remote_show(remote, path) == text.strip()

    def test_a_root_publish_to_a_new_branch_takes_no_file_of_the_repository(
        self, checkout: Path, source: Path, remote: Path
    ) -> None:
        assert publish(checkout, source, ROOT) == 0
        assert remote_files(remote) == sorted(ROOT.paths)

    def test_the_same_files_commit_nothing(
        self, checkout: Path, source: Path, remote: Path, tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:  # fmt: skip
        push_branch(tmp_path, remote, CSHARP_FILES)
        assert publish(checkout, source) == 0
        head = remote_head(remote)
        assert publish(checkout, source) == 0
        assert remote_head(remote) == head
        assert "Coverage is current; nothing to commit." in capsys.readouterr().out
        assert worktrees(checkout) == 1

    def test_changed_files_add_one_commit_in_the_folder(
        self, checkout: Path, source: Path, remote: Path
    ) -> None:
        assert publish(checkout, source) == 0
        write(source, "coverage.md", "# Python coverage\n\nchanged\n")
        assert publish(checkout, source) == 0
        assert commit_count(remote) == 2
        assert remote_show(remote, "python/coverage.md").endswith("changed")

    @pytest.mark.parametrize(
        ("files", "named"),
        [
            ({"notes.txt": "mine\n"}, "notes.txt"),
            ({"python/notes.txt": "mine\n"}, "python/notes.txt"),
            ({"a/b/coverage.xml": "<coverage/>\n"}, "a/b/coverage.xml"),
        ],
    )
    def test_a_branch_with_a_foreign_file_is_refused_and_nothing_is_pushed(
        self, checkout: Path, source: Path, remote: Path, tmp_path: Path,
        files: Mapping[str, str], named: str,
    ) -> None:  # fmt: skip
        push_branch(tmp_path, remote, {**CSHARP_FILES, **files})
        head = remote_head(remote)
        with pytest.raises(
            shared.JobError, match="it is not a coverage branch"
        ) as raised:
            publish(checkout, source)
        assert f"({named})" in str(raised.value)
        assert remote_head(remote) == head
        assert worktrees(checkout) == 1

    def test_missing_files_are_refused_before_the_branch_is_read(
        self, checkout: Path, source: Path, remote: Path
    ) -> None:
        (source / "coverage.md").unlink()
        with pytest.raises(shared.JobError, match="coverage.md missing in"):
            publish(checkout, source)
        assert remote_head(remote) == ""

    @pytest.mark.parametrize(
        ("branch", "message"),
        [
            ("main", "must not be a default branch"),
            ("master", "must not be a default branch"),
            ("HEAD", "must not be a default branch"),
            ("", "must not be a default branch"),
            ("a b", "is not a valid branch name"),
            ("-coverage", "is not a valid branch name"),
        ],
    )
    def test_a_refused_branch_name_writes_nothing(
        self, checkout: Path, source: Path, remote: Path,
        monkeypatch: pytest.MonkeyPatch, branch: str, message: str,
    ) -> None:  # fmt: skip
        monkeypatch.setenv("COVERAGE_BRANCH", branch)
        main_head = remote_head(remote, "main")
        with pytest.raises(shared.JobError, match=message):
            publish(checkout, source)
        assert remote_head(remote, "main") == main_head
        assert git(
            "--git-dir", str(remote), "branch", "--list", cwd=remote
        ).split() == ["main"]

    def test_fewer_than_one_attempt_is_refused(
        self, checkout: Path, source: Path
    ) -> None:
        with pytest.raises(ValueError, match="at least 1"):
            publish(checkout, source, attempts=0)


class TestConcurrentPublish:
    def test_another_language_publishing_first_is_kept_and_the_push_retried(
        self, checkout: Path, source: Path, remote: Path, tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:  # fmt: skip
        pushes: list[int] = []
        runner = racing_runner(tmp_path, remote, [CSHARP_FILES], pushes)
        assert publish(checkout, source, runner=runner) == 0
        assert len(pushes) == 2
        assert remote_files(remote) == sorted([*CSHARP_FILES, *PYTHON.paths])
        assert remote_show(remote, "coverage.svg") == "<svg>csharp</svg>"
        assert remote_show(remote, "python/coverage.svg") == "<svg>python</svg>"
        assert commit_count(remote) == 2
        assert (
            "::warning::[python-tests] the push to 'coverage' was rejected; fetching it again "
            "and retrying once (attempt 2 of 5)." in capsys.readouterr().out
        )

    def test_the_branch_moving_before_each_push_is_retried_until_the_last_attempt(
        self, checkout: Path, source: Path, remote: Path, tmp_path: Path
    ) -> None:
        pushes: list[int] = []
        runner = racing_runner(tmp_path, remote, [CSHARP_FILES, RUST_FILES], pushes)
        assert publish(checkout, source, runner=runner, attempts=3) == 0
        assert len(pushes) == 3
        assert remote_files(remote) == sorted(
            [*CSHARP_FILES, *RUST_FILES, *PYTHON.paths]
        )
        assert commit_count(remote) == 3

    def test_another_job_publishing_the_same_files_leaves_nothing_to_commit(
        self, checkout: Path, source: Path, remote: Path, tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:  # fmt: skip
        same = {
            path: (source / Path(path).name).read_text(encoding="utf-8")
            for path in PYTHON.paths
        }
        pushes: list[int] = []
        runner = racing_runner(tmp_path, remote, [same], pushes)
        assert publish(checkout, source, runner=runner) == 0
        assert len(pushes) == 1
        assert commit_count(remote) == 1
        assert "Coverage is current; nothing to commit." in capsys.readouterr().out

    def test_a_push_rejected_every_time_fails_after_the_set_attempts_without_the_token(
        self, checkout: Path, source: Path, remote: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:  # fmt: skip
        pushes: list[int] = []

        def rejecting(command: Sequence[str], **options: object) -> object:
            if "push" in command:
                pushes.append(1)
                return shared.CommandResult(
                    1,
                    "",
                    "! [rejected] https://user:secret-token@host/repo.git (fetch first)",
                )
            return shared.run_command(command, **options)

        with pytest.raises(shared.JobError) as raised:
            publish(checkout, source, runner=rejecting, attempts=3)
        message = str(raised.value)
        assert len(pushes) == 3
        assert message.startswith("the push to 'coverage' failed 3 times")
        assert "https://***@host/repo.git" in message
        assert "secret-token" not in message + capsys.readouterr().out
        assert remote_head(remote) == ""
        assert worktrees(checkout) == 1


def test_the_csharp_job_publishes_to_the_root_next_to_a_python_folder(
    checkout: Path, remote: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:  # fmt: skip
    job = load_script(
        REPO_ROOT / "tools" / "csharp_tests_job.py", "csharp_job_for_coverage"
    )
    python_files = {
        path: f"python {index}\n" for index, path in enumerate(PYTHON.paths)
    }
    push_branch(tmp_path, remote, python_files)
    files = tmp_path / "csharp-files"
    for name, text in CSHARP_FILES.items():
        write(files, name, text)
    monkeypatch.setenv("CSHARP_COVERAGE_DIR", str(files))
    monkeypatch.chdir(checkout)
    assert job.main(["publish"]) == 0
    assert remote_files(remote) == sorted([*CSHARP_FILES, *python_files])
    assert git(
        "--git-dir", str(remote), "log", "-1", "--format=%s", "coverage", cwd=remote
    ) == ("Update the C# coverage [skip ci]")
    for path, text in python_files.items():
        assert remote_show(remote, path) == text.strip()
    assert "[csharp-tests] published the coverage" in capsys.readouterr().out
