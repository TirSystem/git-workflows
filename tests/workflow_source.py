"""Helpers that read workflow files and the Python embedded in them."""

import importlib.util
import re
import textwrap
from pathlib import Path
from typing import Any  # YAML documents have no fixed shape

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOW_DIRS = (
    REPO_ROOT / ".gitea" / "scoped_workflows",
    REPO_ROOT / ".gitea" / "workflows",
)
CI_WORKFLOW = WORKFLOW_DIRS[0] / "ci.yml"
CD_WORKFLOW = WORKFLOW_DIRS[0] / "cd.yml"
SYNC_SCRIPT = REPO_ROOT / "tools" / "sync_github_metadata.py"
PUBLISH_SCRIPT = REPO_ROOT / "tools" / "publish_wiki.py"

_HEREDOC = re.compile(
    r"^[ \t]*python3 - <<'PY'\r?\n(?P<code>.*?)^[ \t]*PY[ \t]*\r?$",
    re.DOTALL | re.MULTILINE,
)


def workflow_files() -> list[Path]:
    """Return every workflow file in the known workflow directories."""
    files: list[Path] = []
    for directory in WORKFLOW_DIRS:
        if directory.is_dir():
            files += sorted(directory.glob("*.yml")) + sorted(directory.glob("*.yaml"))
    return files


def load_workflow(path: Path) -> dict[str, Any]:
    """Return the parsed YAML document of a workflow file."""
    document = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(document, dict)
    return document


def triggers_of(document: dict[Any, Any]) -> dict[str, Any]:
    """Return the `on` block of a workflow (PyYAML reads the key `on` as True)."""
    triggers = document.get("on", document.get(True))
    assert isinstance(triggers, dict)
    return triggers


def job_of(path: Path, name: str) -> dict[str, Any]:
    """Return one job of a workflow file."""
    job = load_workflow(path)["jobs"][name]
    assert isinstance(job, dict)
    return job


def step_of(job: dict[str, Any], name: str) -> dict[str, Any]:
    """Return the step of a job with this name."""
    return next(step for step in job["steps"] if step.get("name") == name)


def embedded_python(path: Path) -> list[str]:
    """Return the source of each `python3 - <<'PY'` heredoc in a workflow."""
    text = path.read_text(encoding="utf-8")
    return [
        textwrap.dedent(match.group("code").replace("\r\n", "\n"))
        for match in _HEREDOC.finditer(text)
    ]


class ModuleView:
    """A script module, readable and writable by item and by attribute.

    Tests write `sync["request_json"] = fake` or `module.request_json = fake`;
    both set the attribute of the real module, so the functions of the script
    see the replacement.
    """

    # The view shares the module's namespace, so a static lookup finds the
    # attribute too: newer pytest versions record the old value of
    # `monkeypatch.setattr` that way, and undo it with `delattr` when they
    # find none, which left the patched value in place for later tests.
    __slots__ = ("_module", "__dict__")

    def __init__(self, module: Any) -> None:
        object.__setattr__(self, "_module", module)
        object.__setattr__(self, "__dict__", module.__dict__)

    def __getitem__(self, name: str) -> Any:
        return getattr(self._module, name)

    def __setitem__(self, name: str, value: Any) -> None:
        setattr(self._module, name, value)

    def __getattr__(self, name: str) -> Any:
        return getattr(self._module, name)

    def __setattr__(self, name: str, value: Any) -> None:
        setattr(self._module, name, value)


def load_script(path: Path, name: str) -> ModuleView:
    """Import a script file without running its `main` (its name is not `__main__`)."""
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return ModuleView(module)


def load_sync_module(name: str = "sync_github_metadata") -> ModuleView:
    """Import tools/sync_github_metadata.py."""
    return load_script(SYNC_SCRIPT, name)


def load_publish_module(name: str = "publish_wiki") -> ModuleView:
    """Import tools/publish_wiki.py."""
    return load_script(PUBLISH_SCRIPT, name)
