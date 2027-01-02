"""Every pip install of ci.yml is hash-locked (QC-WF-001 criterion 17)."""

import re
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent.parent / "tools"
LOCKS = TOOLS / "locks"
NAMES = sorted(path.stem for path in LOCKS.glob("*.in"))
PIN = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)(?:\[[^\]]*\])?==([^\s;\\]+)")


def pins(path: Path) -> set[tuple[str, str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return {(m[1].lower(), m[2]) for m in map(PIN.match, lines) if m}


def test_every_input_has_its_lock() -> None:
    assert NAMES == sorted(path.stem for path in LOCKS.glob("*.txt"))
    assert len(NAMES) == 8


@pytest.mark.parametrize("name", NAMES)
def test_the_lock_holds_the_pins_of_its_input(name: str) -> None:
    assert pins(LOCKS / f"{name}.in") <= pins(LOCKS / f"{name}.txt")


@pytest.mark.parametrize("name", NAMES)
def test_every_entry_is_pinned_and_hashed(name: str) -> None:
    text = (LOCKS / f"{name}.txt").read_text(encoding="utf-8")
    entries = re.split(r"\n(?=[A-Za-z0-9])", text)
    entries = [entry for entry in entries if not entry.startswith("#")]
    assert entries
    for entry in entries:
        assert PIN.match(entry) and "--hash=sha256:" in entry, entry.splitlines()[0]


@pytest.mark.parametrize(
    ("script", "constants"),
    [
        ("english_comments_job.py", {"english-comments": ["LANGID_REQUIREMENT", "NUMPY_BELOW_SPLIT", "NUMPY_FROM_SPLIT"]}),
        ("validate_repo.py", {"validate": ["PyYAML=PYYAML_VERSION", "shellcheck-py=SHELLCHECK_VERSION", "shfmt-py=SHFMT_VERSION"]}),
        ("framework_checks_job.py", {"framework-checks": ["PyYAML=PYYAML_VERSION"]}),
        ("cpp_tests_job.py", {"cpp-coverage": ["cmake=CMAKE_VERSION", "gcovr=GCOVR_VERSION"]}),
        ("python_tests_job.py", {"test-tools": ["pytest=PYTEST_VERSION", "coverage=COVERAGE_VERSION"], "ruff": ["ruff=RUFF_VERSION"], "pip-audit": ["pip-audit=PIP_AUDIT_VERSION"]}),
    ],
)  # fmt: skip
def test_the_constants_equal_the_locks(
    script: str, constants: dict[str, list[str]]
) -> None:
    source = (TOOLS / script).read_text(encoding="utf-8")

    def value(constant: str) -> str:
        found = re.search(rf'^{constant} = "([^"]+)"', source, re.MULTILINE)
        assert found, constant
        return found[1]

    for lock, wanted in constants.items():
        for item in wanted:
            if "=" in item:
                package, constant = item.split("=")
                expected = (package.lower(), value(constant))
            else:
                expected = (value(item).split("==")[0], value(item).split("==")[1])
            assert expected in pins(LOCKS / f"{lock}.txt")
