"""Offline tests for tools/csharp_tests_job.py (MIL-028, ADR-0020).

The detect and publish steps run against real git repositories in tmp_path, with a bare
repository on disk as `origin`. The run step gets a fake runner that answers for curl, bash,
dotnet and dotnet-coverage, so no SDK is installed and no host is contacted.
"""

import json
import shutil
import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path

import pytest
from workflow_source import REPO_ROOT, load_script, load_workflow, triggers_of

job = load_script(REPO_ROOT / "tools" / "csharp_tests_job.py", "csharp_tests_job")
badges = load_script(REPO_ROOT / "tools" / "badges.py", "badges_for_csharp_tests")
QUALITY_CHECKS_CSHARP = REPO_ROOT / ".gitea" / "workflows" / "quality-checks-csharp.yml"
GIT = shutil.which("git")
JOB_ENVIRONMENT = (
    "GITHUB_OUTPUT",
    "RUNNER_TEMP",
    "CSHARP_COVERAGE_DIR",
    "COVERAGE_BRANCH",
)

pytestmark = pytest.mark.skipif(
    GIT is None, reason="git is needed for the detect and publish steps"
)

PORTABLE_PROJECT = (
    '<Project Sdk="Microsoft.NET.Sdk">\n'
    "  <PropertyGroup><TargetFramework>net10.0</TargetFramework></PropertyGroup>\n"
    "</Project>\n"
)
WINDOWS_PROJECT = (
    '<Project Sdk="Microsoft.NET.Sdk">\n'
    "  <PropertyGroup><TargetFramework>net10.0-windows10.0.19041.0</TargetFramework></PropertyGroup>\n"
    "</Project>\n"
)
TEST_PROJECT = (
    '<Project Sdk="Microsoft.NET.Sdk">\n'
    "  <PropertyGroup><TargetFramework>net10.0</TargetFramework></PropertyGroup>\n"
    '  <ItemGroup><PackageReference Include="Microsoft.NET.Test.Sdk" Version="18.0.0" /></ItemGroup>\n'
    "</Project>\n"
)
REPORT = (
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<coverage line-rate="0.6" branch-rate="1" version="1.9" timestamp="1764950400" '
    'lines-covered="3" lines-valid="5" branches-covered="0" branches-valid="0">\n'
    "  <packages>\n"
    '    <package name="Calc" line-rate="0.5">\n'
    "      <classes>\n"
    '        <class name="Calc.Adder" filename="src/Calc/Adder.cs" line-rate="0.5">\n'
    '          <methods><method name="Add"><lines><line number="3" hits="1" /></lines></method></methods>\n'
    '          <lines><line number="3" hits="1" /><line number="4" hits="0" /></lines>\n'
    "        </class>\n"
    '        <class name="Calc.Adder/Inner" filename="src/Calc/Adder.cs" line-rate="0.5">\n'
    '          <lines><line number="3" hits="0" /><line number="9" hits="0" /></lines>\n'
    "        </class>\n"
    "      </classes>\n"
    "    </package>\n"
    '    <package name="Calc.Format" line-rate="1">\n'
    "      <classes>\n"
    '        <class name="Calc.Format.Text" filename="src/Format/Text.cs" line-rate="1">\n'
    '          <lines><line number="1" hits="2" /><line number="2" hits="5" /></lines>\n'
    "        </class>\n"
    "      </classes>\n"
    "    </package>\n"
    "  </packages>\n"
    "</coverage>\n"
)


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


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in JOB_ENVIRONMENT:
        monkeypatch.delenv(name, raising=False)


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    """An empty git repository with one commit on main."""
    root = tmp_path / "repo"
    root.mkdir()
    git("init", "-q", "-b", "main", cwd=root)
    write(root, "README.md", "readme\n")
    git("add", "-A", cwd=root)
    git("commit", "-q", "-m", "init", cwd=root)
    return root


def track(root: Path, files: Mapping[str, str]) -> None:
    for name, text in files.items():
        write(root, name, text)
    git("add", "-A", cwd=root)


def detect_in(root: Path, capsys: pytest.CaptureFixture[str]) -> tuple[int, str]:
    code = job.detect(job.run_command, root)
    return code, capsys.readouterr().out


# --- detect ---------------------------------------------------------------------------------


class TestDetect:
    def test_detect_is_false_without_csharp(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code, out = detect_in(repo, capsys)
        assert code == 0
        assert out.strip() == "csharp=false"

    @pytest.mark.parametrize("name", ["App.sln", "App.slnx", "src/App/App.csproj"])
    def test_detect_is_true_with_a_solution_or_project(
        self, repo: Path, capsys: pytest.CaptureFixture[str], name: str
    ) -> None:
        track(repo, {name: PORTABLE_PROJECT})
        code, out = detect_in(repo, capsys)
        assert (code, out.splitlines()[-1]) == (0, "csharp=true")

    def test_detect_reads_tracked_files_only(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        write(repo, "App.csproj", PORTABLE_PROJECT)
        _, out = detect_in(repo, capsys)
        assert out.strip() == "csharp=false"

    @pytest.mark.parametrize("prefix", ["framework/", "shared-scripts/"])
    def test_detect_ignores_framework_and_fetched_scripts(
        self, repo: Path, capsys: pytest.CaptureFixture[str], prefix: str
    ) -> None:
        track(
            repo,
            {f"{prefix}tool/Tool.csproj": PORTABLE_PROJECT, f"{prefix}Tool.sln": ""},
        )
        _, out = detect_in(repo, capsys)
        assert out.strip() == "csharp=false"

    def test_detect_is_false_with_the_opt_out_file_and_tells_why(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(
            repo,
            {
                "App.sln": "",
                ".csharp-tests-off": "\nTested by the vendor's pipeline\nmore\n",
            },
        )
        _, out = detect_in(repo, capsys)
        assert (
            "::notice::[csharp-tests] not tested: .csharp-tests-off says 'Tested by the vendor's pipeline'."
            in out
        )
        assert out.splitlines()[-1] == "csharp=false"

    def test_detect_opt_out_without_a_reason_says_so(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {"App.sln": "", ".csharp-tests-off": ""})
        _, out = detect_in(repo, capsys)
        assert "says 'no reason given'" in out

    def test_detect_warns_when_every_project_targets_only_windows(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        multi = WINDOWS_PROJECT.replace(
            "<TargetFramework>net10.0-windows10.0.19041.0</TargetFramework>",
            "<TargetFrameworks>net10.0-windows;net9.0-windows</TargetFrameworks>",
        )
        track(repo, {"App.sln": "", "a/A.csproj": WINDOWS_PROJECT, "b/B.csproj": multi})
        _, out = detect_in(repo, capsys)
        assert (
            "::warning::[csharp-tests] every project targets only Windows (a/A.csproj, b/B.csproj)"
            in out
        )
        assert out.splitlines()[-1] == "csharp=false"

    @pytest.mark.parametrize(
        "frameworks",
        [
            "<TargetFramework>net10.0</TargetFramework>",
            "<TargetFrameworks>net10.0;net10.0-windows</TargetFrameworks>",
        ],
    )
    def test_detect_is_true_when_one_target_is_portable(
        self, repo: Path, capsys: pytest.CaptureFixture[str], frameworks: str
    ) -> None:
        portable = f'<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup>{frameworks}</PropertyGroup></Project>\n'
        track(repo, {"win/Win.csproj": WINDOWS_PROJECT, "lib/Lib.csproj": portable})
        _, out = detect_in(repo, capsys)
        assert "::warning::" not in out
        assert out.splitlines()[-1] == "csharp=true"

    @pytest.mark.parametrize(
        "text",
        [
            "<Project><PropertyGroup>",
            "",
            '<Project Sdk="Microsoft.NET.Sdk" />\n',
            '<!DOCTYPE x [<!ENTITY a "b">]><x/>',
        ],
        ids=["unparsable", "empty", "no-target-framework", "entity"],
    )
    def test_detect_counts_an_unreadable_project_as_not_windows_only(
        self, repo: Path, capsys: pytest.CaptureFixture[str], text: str
    ) -> None:
        track(repo, {"App.csproj": text})
        code, out = detect_in(repo, capsys)
        assert (code, out.splitlines()[-1]) == (0, "csharp=true")

    def test_detect_appends_to_github_output(
        self,
        repo: Path,
        tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        output = write(tmp_path, "output.txt", "earlier=1\n")
        monkeypatch.setenv("GITHUB_OUTPUT", str(output))
        track(repo, {"App.slnx": ""})
        detect_in(repo, capsys)
        assert output.read_bytes() == b"earlier=1\ncsharp=true\n"

    def test_detect_never_fails_outside_a_repository(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        plain = tmp_path / "plain"
        plain.mkdir()
        code, out = detect_in(plain, capsys)
        assert code == 0
        assert "::warning::[csharp-tests] the repository could not be read" in out
        assert out.splitlines()[-1] == "csharp=false"


# --- choice of the target and of the SDK ----------------------------------------------------


class TestTarget:
    def test_the_configured_project_wins(self, tmp_path: Path) -> None:
        write(tmp_path, "src/App/App.csproj", "")
        write(tmp_path, ".csharp-tests-project", "\nsrc/App/App.csproj\n")
        assert job.choose_target(tmp_path, ["A.sln", "B.sln"]) == "src/App/App.csproj"

    @pytest.mark.parametrize(
        "target", ["/etc/App.csproj", "../App.csproj", "src/../../App.csproj", ""]
    )
    def test_a_configured_path_outside_the_repository_is_refused(
        self, tmp_path: Path, target: str
    ) -> None:
        write(tmp_path, ".csharp-tests-project", target + "\n")
        with pytest.raises(job.JobError, match="must name a relative path"):
            job.choose_target(tmp_path, [])

    def test_a_configured_path_that_does_not_exist_is_refused(
        self, tmp_path: Path
    ) -> None:
        write(tmp_path, ".csharp-tests-project", "Missing.sln\n")
        with pytest.raises(job.JobError, match="'Missing.sln', which does not exist"):
            job.choose_target(tmp_path, ["App.sln"])

    @pytest.mark.parametrize(
        ("files", "target"),
        [
            (["App.slnx", "src/A.csproj", "tests/B.csproj"], "App.slnx"),
            (["App.sln", "src/A.csproj"], "App.sln"),
            (["src/A.csproj"], "src/A.csproj"),
        ],
    )
    def test_the_only_solution_else_the_only_project_is_chosen(
        self, tmp_path: Path, files: list[str], target: str
    ) -> None:
        assert job.choose_target(tmp_path, files) == target

    @pytest.mark.parametrize(
        ("files", "candidates"),
        [
            (["A.sln", "B.slnx", "src/C.csproj"], "candidates: A.sln, B.slnx"),
            (
                ["src/A.csproj", "tests/B.csproj"],
                "candidates: src/A.csproj, tests/B.csproj",
            ),
            ([], "candidates: none"),
        ],
    )
    def test_no_single_candidate_is_an_error_naming_them_and_the_file(
        self, tmp_path: Path, files: list[str], candidates: str
    ) -> None:
        with pytest.raises(job.JobError, match=candidates) as raised:
            job.choose_target(tmp_path, files)
        assert ".csharp-tests-project" in str(raised.value)


class TestSdkVersion:
    def test_the_default_equals_the_default_of_quality_checks_csharp(self) -> None:
        inputs = triggers_of(load_workflow(QUALITY_CHECKS_CSHARP))["workflow_call"][
            "inputs"
        ]
        assert job.DEFAULT_SDK_VERSION == inputs["dotnet-sdk-version"]["default"]

    def test_the_exact_version_of_global_json_is_used(self, tmp_path: Path) -> None:
        write(
            tmp_path,
            "global.json",
            '{"sdk": {"version": "10.0.100", "rollForward": "disable"}}\n',
        )
        assert job.sdk_version(tmp_path) == "10.0.100"

    def test_without_global_json_the_default_is_used(self, tmp_path: Path) -> None:
        assert job.sdk_version(tmp_path) == job.DEFAULT_SDK_VERSION

    @pytest.mark.parametrize(
        "text",
        ['{"sdk": {"version": "10.0.x"}}', '{"sdk": {"version": "10.0"}}', '{"sdk": {}}', '{"sdk": "10.0.100"}', "[]",
         '{"sdk": {"version": 10}}'],
    )  # fmt: skip
    def test_a_version_that_is_not_exact_gives_the_default(
        self, tmp_path: Path, text: str, capsys: pytest.CaptureFixture[str]
    ) -> None:
        write(tmp_path, "global.json", text)
        assert job.sdk_version(tmp_path) == job.DEFAULT_SDK_VERSION
        assert (
            "::notice::[csharp-tests] global.json has no exact sdk.version"
            in capsys.readouterr().out
        )

    def test_an_unparsable_global_json_gives_the_default_with_a_warning(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        write(tmp_path, "global.json", "{ not json")
        assert job.sdk_version(tmp_path) == job.DEFAULT_SDK_VERSION
        assert (
            "::warning::[csharp-tests] global.json cannot be read"
            in capsys.readouterr().out
        )


# --- test projects and the settings file ----------------------------------------------------


class TestTestProjects:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            (TEST_PROJECT, True),
            (
                "<Project><PropertyGroup><IsTestProject> true </IsTestProject></PropertyGroup></Project>",
                True,
            ),
            (
                "<Project><PropertyGroup><IsTestProject>false</IsTestProject></PropertyGroup></Project>",
                False,
            ),
            (
                '<Project><ItemGroup><PackageReference Include="xunit" /></ItemGroup></Project>',
                False,
            ),
            (PORTABLE_PROJECT, False),
            ("<Project>", False),
        ],
        ids=[
            "test-sdk",
            "is-test-project",
            "is-test-project-false",
            "other-package",
            "library",
            "unparsable",
        ],
    )
    def test_a_test_project_is_recognised(
        self, tmp_path: Path, text: str, expected: bool
    ) -> None:
        assert job.is_test_project(write(tmp_path, "P.csproj", text)) is expected

    def test_an_old_project_with_a_namespace_is_read(self, tmp_path: Path) -> None:
        text = TEST_PROJECT.replace(
            "<Project ",
            '<Project xmlns="http://schemas.microsoft.com/developer/msbuild/2003" ',
        )
        assert job.is_test_project(write(tmp_path, "P.csproj", text))

    @pytest.mark.parametrize(
        ("properties", "name"),
        [
            ("<AssemblyName>Calc.UnitTests</AssemblyName>", "Calc.UnitTests"),
            ("", "Calc.Tests"),
            ("<AssemblyName>$(MSBuildProjectName).X</AssemblyName>", "Calc.Tests"),
            ("<AssemblyName> </AssemblyName>", "Calc.Tests"),
        ],
    )
    def test_the_assembly_name_is_the_property_else_the_file_name(
        self, tmp_path: Path, properties: str, name: str
    ) -> None:
        path = write(
            tmp_path,
            "Calc.Tests.csproj",
            f"<Project><PropertyGroup>{properties}</PropertyGroup></Project>",
        )
        assert job.assembly_name(path) == name

    def test_only_test_assemblies_are_excluded(self, tmp_path: Path) -> None:
        write(tmp_path, "src/Calc/Calc.csproj", PORTABLE_PROJECT)
        write(tmp_path, "tests/Calc.Tests/Calc.Tests.csproj", TEST_PROJECT)
        files = ["src/Calc/Calc.csproj", "tests/Calc.Tests/Calc.Tests.csproj"]
        assert job.excluded_assemblies(tmp_path, files) == ["Calc.Tests"]

    def test_the_settings_exclude_each_test_assembly_by_an_escaped_pattern(
        self,
    ) -> None:
        settings = job.coverage_settings(["Calc.Tests", "A+B.Tests", "Calc.Tests"])
        assert settings.count("<ModulePath>") == 2
        assert r"<ModulePath>.*[\\/]Calc\.Tests\.dll$</ModulePath>" in settings
        assert r"<ModulePath>.*[\\/]A\+B\.Tests\.dll$</ModulePath>" in settings
        assert settings.startswith(
            '<?xml version="1.0" encoding="utf-8"?>\n<Configuration>\n  <CodeCoverage>\n'
        )

    def test_the_settings_without_test_projects_exclude_nothing(self) -> None:
        assert "<ModulePaths>" not in job.coverage_settings([])


# --- runtimes of the target frameworks ------------------------------------------------------


def project_with(frameworks: str) -> str:
    return f'<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup>{frameworks}</PropertyGroup></Project>\n'


BUILD_PROPS = (
    "<Project>\n"
    "  <PropertyGroup><TargetFramework>net10.0</TargetFramework></PropertyGroup>\n"
    "  <PropertyGroup Condition=\"'$(OS)' == 'Windows_NT'\">\n"
    "    <TargetFramework>net10.0-windows10.0.19041.0</TargetFramework>\n"
    "  </PropertyGroup>\n"
    "</Project>\n"
)
PROJECT_WITHOUT_FRAMEWORK = '<Project Sdk="Microsoft.NET.Sdk" />\n'


class TestRuntimeChannels:
    def channels(
        self, root: Path, files: Mapping[str, str], version: str = "11.0.100"
    ) -> list[str]:
        for name, text in files.items():
            write(root, name, text)
        return job.runtime_channels(root, list(files), version)

    def test_the_channel_of_directory_build_props_is_found(
        self, tmp_path: Path
    ) -> None:
        files = {
            "Directory.Build.props": BUILD_PROPS,
            "src/App/App.csproj": PROJECT_WITHOUT_FRAMEWORK,
        }
        assert self.channels(tmp_path, files) == ["10.0"]

    def test_the_channel_of_directory_build_targets_is_found(
        self, tmp_path: Path
    ) -> None:
        files = {
            "src/Directory.Build.targets": project_with(
                "<TargetFramework>net9.0</TargetFramework>"
            )
        }
        assert self.channels(tmp_path, files) == ["9.0"]

    def test_the_channels_of_csproj_files_are_found(self, tmp_path: Path) -> None:
        files = {
            "src/A/A.csproj": project_with("<TargetFramework>net8.0</TargetFramework>"),
            "src/B/B.csproj": project_with("<TargetFrameworks>net9.0;net11.0</TargetFrameworks>"),
        }  # fmt: skip
        assert self.channels(tmp_path, files) == ["8.0", "9.0"]

    def test_a_windows_target_counts_by_its_major(self, tmp_path: Path) -> None:
        files = {"App.csproj": WINDOWS_PROJECT}
        assert self.channels(tmp_path, files) == ["10.0"]

    def test_a_target_of_the_sdk_major_needs_no_runtime(self, tmp_path: Path) -> None:
        files = {"Directory.Build.props": BUILD_PROPS, "App.csproj": PORTABLE_PROJECT}
        assert self.channels(tmp_path, files, "10.0.401") == []

    def test_several_majors_are_sorted_and_unique(self, tmp_path: Path) -> None:
        files = {
            "a/A.csproj": project_with("<TargetFrameworks>net9.0;NET8.0;net10.0</TargetFrameworks>"),
            "b/B.csproj": project_with("<TargetFramework>net8.0-android</TargetFramework>"),
            "Directory.Build.props": BUILD_PROPS,
        }  # fmt: skip
        assert self.channels(tmp_path, files) == ["8.0", "9.0", "10.0"]

    @pytest.mark.parametrize(
        "framework",
        ["netstandard2.0", "netstandard2.1", "netcoreapp3.1", "net48", "net4.8", "net472", "$(Target)", "net10"],
    )  # fmt: skip
    def test_other_frameworks_are_ignored(self, tmp_path: Path, framework: str) -> None:
        files = {
            "Lib.csproj": project_with(
                f"<TargetFramework>{framework}</TargetFramework>"
            )
        }
        assert self.channels(tmp_path, files) == []

    def test_other_files_are_not_read(self, tmp_path: Path) -> None:
        files = {
            "Directory.Packages.props": project_with("<TargetFramework>net8.0</TargetFramework>"),
            "src/App.props": project_with("<TargetFramework>net8.0</TargetFramework>"),
        }  # fmt: skip
        assert self.channels(tmp_path, files) == []

    @pytest.mark.parametrize(
        "text",
        ["<Project><PropertyGroup>", "", '<!DOCTYPE x [<!ENTITY a "b">]><x/>'],
        ids=["unparsable", "empty", "entity"],
    )
    def test_an_unreadable_file_is_skipped(self, tmp_path: Path, text: str) -> None:
        files = {
            "Directory.Build.props": text,
            "App.csproj": project_with("<TargetFramework>net9.0</TargetFramework>"),
        }
        assert self.channels(tmp_path, files) == ["9.0"]

    def test_a_missing_file_is_skipped(self, tmp_path: Path) -> None:
        assert job.runtime_channels(tmp_path, ["Gone.csproj"], "11.0.100") == []


# --- run ------------------------------------------------------------------------------------


class FakeRunner:
    """Runs git for real and stands in for curl, bash, dotnet and dotnet-coverage."""

    def __init__(
        self,
        test_code: int = 0,
        report: str | None = REPORT,
        failing: str = "",
        failing_arguments: Sequence[str] = (),
    ) -> None:
        self.test_code = test_code
        self.report = report
        self.failing = failing
        self.failing_arguments = failing_arguments
        self.calls: list[tuple[list[str], Mapping[str, str] | None]] = []

    def __call__(
        self,
        command: Sequence[str],
        *,
        cwd: Path | None = None,
        env: Mapping[str, str] | None = None,
        capture: bool = False,
    ) -> object:
        if command[0] == "git":
            return job.run_command(command, cwd=cwd, env=env, capture=capture)
        self.calls.append((list(command), env))
        if self.failing and self.failing in command[0]:
            return job.CommandResult(1)
        if self.failing_arguments and all(
            argument in command for argument in self.failing_arguments
        ):
            return job.CommandResult(1)
        if command[1:2] == ["collect"]:
            if self.report is not None and self.test_code == 0:
                output = Path(command[command.index("-o") + 1])
                output.write_text(self.report, encoding="utf-8", newline="\n")
            return job.CommandResult(self.test_code)
        return job.CommandResult(0)

    def command(self, program: str) -> list[str]:
        return next(
            command for command, _ in self.calls if Path(command[0]).name == program
        )

    def environment(self, subcommand: str) -> Mapping[str, str]:
        found = next(env for command, env in self.calls if command[1:2] == [subcommand])
        assert found is not None
        return found


@pytest.fixture()
def csharp_repo(repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A C# repository as the working directory, with the runner's folders in tmp_path."""
    track(
        repo,
        {
            "Calc.slnx": "<Solution />\n",
            "src/Calc/Calc.csproj": PORTABLE_PROJECT,
            "tests/Calc.Tests/Calc.Tests.csproj": TEST_PROJECT,
        },
    )
    monkeypatch.setenv("RUNNER_TEMP", str(tmp_path / "runner-temp"))
    monkeypatch.chdir(repo)
    return repo


def output_dir(tmp_path: Path) -> Path:
    return tmp_path / "runner-temp" / "csharp-coverage"


class TestRun:
    def test_run_installs_the_pinned_sdk_and_tool_and_collects_coverage(
        self, csharp_repo: Path, tmp_path: Path
    ) -> None:
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        work = tmp_path / "runner-temp" / "csharp-tests"
        assert runner.command("curl") == [
            "curl",
            "-fsSL",
            job.DOTNET_INSTALL_URL,
            "-o",
            str(work / "dotnet-install.sh"),
        ]
        assert runner.command("bash")[2:] == [
            "--version",
            "10.0.405",
            "--install-dir",
            str(work / "dotnet"),
            "--no-path",
        ]
        assert runner.command("dotnet")[1:] == [
            "tool", "install", "dotnet-coverage", "--version", "18.12.0", "--tool-path", str(work / "tools"),
        ]  # fmt: skip
        assert runner.command("dotnet-coverage")[1:] == [
            "collect", "dotnet test Calc.slnx --nologo", "-f", "cobertura",
            "-o", str(work / "coverage.cobertura.xml"), "--settings", str(work / "coverage.settings.xml"),
        ]  # fmt: skip
        environment = runner.environment("collect")
        assert environment["DOTNET_ROOT"] == str(work / "dotnet")
        assert environment["PATH"].split(job.os.pathsep)[0] == str(work / "dotnet")
        settings = (work / "coverage.settings.xml").read_text(encoding="utf-8")
        assert r".*[\\/]Calc\.Tests\.dll$" in settings

    def test_run_uses_the_sdk_of_global_json(self, csharp_repo: Path) -> None:
        track(csharp_repo, {"global.json": '{"sdk": {"version": "10.0.100"}}'})
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        assert runner.command("bash")[3] == "10.0.100"

    def test_a_failed_build_or_test_is_red_and_names_the_target(
        self, csharp_repo: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(["run"], FakeRunner(test_code=1)) == 1
        out = capsys.readouterr().out
        assert (
            "::error::[csharp-tests] the build or a test of 'Calc.slnx' failed (exit code 1)."
            in out
        )
        assert not output_dir(tmp_path).exists()

    @pytest.mark.parametrize(
        ("failing", "message"),
        [
            ("curl", "the download of dotnet-install.sh failed"),
            ("bash", "the install of the .NET SDK 10.0.405 failed"),
            ("dotnet", "the install of dotnet-coverage 18.12.0 failed"),
        ],
    )
    def test_a_failed_install_is_red(
        self,
        csharp_repo: Path,
        failing: str,
        message: str,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        runner = FakeRunner(failing=failing)
        assert job.main(["run"], runner) == 1
        assert f"::error::[csharp-tests] {message}" in capsys.readouterr().out
        assert not any(command[1:2] == ["collect"] for command, _ in runner.calls)

    def test_passing_tests_without_a_report_are_red(
        self, csharp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(["run"], FakeRunner(report=None)) == 1
        assert "passed but dotnet-coverage wrote no report" in capsys.readouterr().out

    def test_a_report_with_no_valid_lines_is_red(
        self, csharp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        empty = '<coverage lines-covered="0" lines-valid="0" timestamp="5"><packages /></coverage>\n'
        assert job.main(["run"], FakeRunner(report=empty)) == 1
        assert "has no valid lines" in capsys.readouterr().out

    def test_no_single_target_is_red_before_anything_is_installed(
        self, csharp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(csharp_repo, {"Other.sln": ""})
        runner = FakeRunner()
        assert job.main(["run"], runner) == 1
        assert "candidates: Calc.slnx, Other.sln" in capsys.readouterr().out
        assert runner.calls == []

    def test_run_writes_the_three_files_and_prints_the_coverage(
        self, csharp_repo: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(["run"], FakeRunner()) == 0
        assert sorted(path.name for path in output_dir(tmp_path).iterdir()) == sorted(
            job.COVERAGE_FILES
        )
        assert (
            "line coverage of 'Calc.slnx': 3 of 5 lines (60%); there is no minimum."
            in capsys.readouterr().out
        )

    def test_run_writes_to_the_configured_folder(
        self, csharp_repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("CSHARP_COVERAGE_DIR", str(tmp_path / "chosen"))
        assert job.main(["run"], FakeRunner()) == 0
        assert (tmp_path / "chosen" / "coverage.svg").is_file()

    def test_the_report_timestamp_is_zeroed_and_nothing_else_changes(
        self, csharp_repo: Path, tmp_path: Path
    ) -> None:
        assert job.main(["run"], FakeRunner()) == 0
        written = (output_dir(tmp_path) / "coverage.xml").read_text(encoding="utf-8")
        assert written == REPORT.replace('timestamp="1764950400"', 'timestamp="0"')

    def test_a_second_run_with_the_same_coverage_gives_the_same_bytes(
        self, csharp_repo: Path, tmp_path: Path
    ) -> None:
        assert job.main(["run"], FakeRunner()) == 0
        first = {
            name: (output_dir(tmp_path) / name).read_bytes()
            for name in job.COVERAGE_FILES
        }
        later = REPORT.replace("1764950400", "1764999999")
        assert job.main(["run"], FakeRunner(report=later)) == 0
        assert {
            name: (output_dir(tmp_path) / name).read_bytes()
            for name in job.COVERAGE_FILES
        } == first

    def test_the_summary_has_the_total_and_one_row_per_assembly(
        self, csharp_repo: Path, tmp_path: Path
    ) -> None:
        assert job.main(["run"], FakeRunner()) == 0
        summary = (output_dir(tmp_path) / "coverage.md").read_bytes().decode("utf-8")
        assert summary == (
            "# C# coverage\n"
            "\n"
            "Line coverage: **60%** (3 of 5 lines).\n"
            "\n"
            "| Assembly | Lines covered | Lines valid | Coverage |\n"
            "| --- | ---: | ---: | ---: |\n"
            "| Calc | 1 | 3 | 33% |\n"
            "| Calc.Format | 2 | 2 | 100% |\n"
        )

    def test_the_badge_is_the_coverage_badge_of_badges_py(
        self, csharp_repo: Path, tmp_path: Path
    ) -> None:
        assert job.main(["run"], FakeRunner()) == 0
        badge = (output_dir(tmp_path) / "coverage.svg").read_text(encoding="utf-8")
        assert badge == badges.render("coverage", "60%", badges.YELLOW)

    @pytest.mark.parametrize(
        ("percent", "color"),
        [
            (59, "RED"),
            (60, "YELLOW"),
            (79, "YELLOW"),
            (80, "GREEN"),
            (0, "RED"),
            (100, "GREEN"),
        ],
    )
    def test_the_badge_colour_follows_the_default_limits(
        self, percent: int, color: str
    ) -> None:
        assert f'fill="{badges[color]}"' in job.badge_svg(percent)

    @pytest.mark.parametrize(
        ("covered", "valid", "text"),
        [
            (0, 0, "n/a"),
            (0, 3, "0%"),
            (1, 200, "1%"),
            (1, 201, "0%"),
            (2, 3, "67%"),
            (3, 3, "100%"),
        ],
    )
    def test_a_package_percentage_is_rounded_half_up(
        self, covered: int, valid: int, text: str
    ) -> None:
        assert job.percent_text(covered, valid) == text

    def test_a_package_name_with_a_bar_is_escaped(self) -> None:
        coverage = job.Coverage(1, 1, 100, (job.PackageCoverage("A|B", 1, 1),))
        assert "| A\\|B | 1 | 1 | 100% |" in job.summary_markdown(coverage)

    def test_a_second_run_with_the_packages_in_another_order_gives_the_same_bytes(
        self, csharp_repo: Path, tmp_path: Path
    ) -> None:
        assert job.main(["run"], FakeRunner()) == 0
        first = {
            name: (output_dir(tmp_path) / name).read_bytes()
            for name in job.COVERAGE_FILES
        }
        head, rest = REPORT.split('    <package name="Calc" ', 1)
        calc, format_and_tail = rest.split('    <package name="Calc.Format" ', 1)
        format_block, tail = format_and_tail.split("  </packages>\n", 1)
        swapped = (
            head
            + '    <package name="Calc.Format" ' + format_block
            + '    <package name="Calc" ' + calc
            + "  </packages>\n" + tail
        ).replace("1764950400", "1764999999")  # fmt: skip
        assert swapped != REPORT
        assert job.main(["run"], FakeRunner(report=swapped)) == 0
        assert {
            name: (output_dir(tmp_path) / name).read_bytes()
            for name in job.COVERAGE_FILES
        } == first


def package_block(name: str, hits: int = 1) -> str:
    return (
        f'    <package name="{name}" line-rate="1">\n'
        "      <classes>\n"
        f'        <class name="{name}.Type" filename="src/{name}/Type.cs" line-rate="1">\n'
        f'          <lines><line number="1" hits="{hits}" /></lines>\n'
        "        </class>\n"
        "      </classes>\n"
        "    </package>\n"
    )


def cobertura(packages: Sequence[str], timestamp: str = "1764950400") -> bytes:
    """A Cobertura report laid out as dotnet-coverage writes it, with the given blocks."""
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        f'<coverage line-rate="1" branch-rate="1" version="1.9" timestamp="{timestamp}" '
        f'lines-covered="{len(packages)}" lines-valid="{len(packages)}">\n'
        "  <packages>\n" + "".join(packages) + "  </packages>\n"
        "</coverage>\n"
    ).encode("utf-8")


# the order of two runs of one commit in a real repository (the test projects run in parallel)
FIRST_RUN_ORDER = (
    "Domain",
    "Application",
    "TestSupport",
    "Infrastructure",
    "repofoundry",
)
SECOND_RUN_ORDER = (
    "Domain",
    "Application",
    "Infrastructure",
    "TestSupport",
    "repofoundry",
)


class TestNormalizedReport:
    def test_reports_differing_in_package_order_and_timestamp_give_the_same_bytes(
        self,
    ) -> None:
        first = cobertura([package_block(name) for name in FIRST_RUN_ORDER], "1")
        second = cobertura([package_block(name) for name in SECOND_RUN_ORDER], "2")
        assert job.normalized_report(first) == job.normalized_report(second)

    def test_the_packages_come_out_in_order_of_name_and_nothing_else_changes(
        self,
    ) -> None:
        report = cobertura([package_block(name) for name in FIRST_RUN_ORDER])
        expected = cobertura(
            [package_block(name) for name in sorted(FIRST_RUN_ORDER)], "0"
        )
        assert job.normalized_report(report) == expected

    def test_a_report_with_one_package_changes_only_its_timestamp(self) -> None:
        report = cobertura([package_block("Calc")])
        assert job.normalized_report(report) == cobertura([package_block("Calc")], "0")

    @pytest.mark.parametrize(
        "packages",
        ["", "  <packages />\n", "  <packages></packages>\n", "  <packages>\n  </packages>\n"],
    )  # fmt: skip
    def test_a_report_without_packages_changes_only_its_timestamp(
        self, packages: str
    ) -> None:
        report = f'<coverage timestamp="7" lines-covered="0" lines-valid="0">\n{packages}</coverage>\n'
        assert job.normalized_report(report.encode("utf-8")) == report.replace(
            'timestamp="7"', 'timestamp="0"'
        ).encode("utf-8")

    def test_packages_with_the_same_name_keep_their_order(self) -> None:
        blocks = [package_block("B"), package_block("A", 1), package_block("A", 2)]
        expected = [blocks[1], blocks[2], blocks[0]]
        assert job.normalized_report(cobertura(blocks)) == cobertura(expected, "0")

    def test_a_self_closing_package_is_sorted_with_the_others(self) -> None:
        empty = '    <package name="A" line-rate="1" />\n'
        report = cobertura([package_block("B"), empty])
        assert job.normalized_report(report) == cobertura(
            [empty, package_block("B")], "0"
        )

    def test_the_normalized_report_is_still_read_as_before(
        self, tmp_path: Path
    ) -> None:
        report = cobertura([package_block(name) for name in FIRST_RUN_ORDER])
        original = write(tmp_path, "original.xml", report.decode("utf-8"))
        normalized = tmp_path / "normalized.xml"
        normalized.write_bytes(job.normalized_report(report))
        assert job.read_report(normalized) == job.read_report(original)
        assert badges.read_coverage(normalized) == badges.read_coverage(original)


def runtime_repo(csharp_repo: Path) -> Path:
    """The C# repository pinned to SDK 11 with net10.0 and net9.0 projects."""
    track(
        csharp_repo,
        {
            "global.json": '{"sdk": {"version": "11.0.100"}}',
            "Directory.Build.props": BUILD_PROPS,
            "src/Calc/Calc.csproj": PROJECT_WITHOUT_FRAMEWORK,
            "src/Old/Old.csproj": project_with("<TargetFramework>net9.0</TargetFramework>"),
        },
    )  # fmt: skip
    return csharp_repo


def program_and_arguments(command: Sequence[str]) -> list[str]:
    return [Path(command[0]).name, *command[1:]]


class TestRunRuntimes:
    def test_run_installs_the_sdk_then_each_runtime_before_the_tests(
        self, csharp_repo: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        runtime_repo(csharp_repo)
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        work = tmp_path / "runner-temp" / "csharp-tests"
        script, sdk_dir = str(work / "dotnet-install.sh"), str(work / "dotnet")
        target = ["--install-dir", sdk_dir, "--no-path"]
        calls = [program_and_arguments(command) for command, _ in runner.calls]
        assert calls[:6] == [
            ["curl", "-fsSL", job.DOTNET_INSTALL_URL, "-o", script],
            ["bash", script, "--version", "11.0.100", *target],
            ["bash", script, "--runtime", "dotnet", "--channel", "9.0", *target],
            ["bash", script, "--runtime", "aspnetcore", "--channel", "9.0", *target],
            ["bash", script, "--runtime", "dotnet", "--channel", "10.0", *target],
            ["bash", script, "--runtime", "aspnetcore", "--channel", "10.0", *target],
        ]
        assert [call[0] for call in calls].count("curl") == 1
        assert [call[1:2] for call in calls].index(["collect"]) > 5
        out = capsys.readouterr().out
        assert (
            "Installed the dotnet and aspnetcore runtimes 9.0, 10.0 for the target frameworks.\n"
            "Testing Calc.slnx with the .NET SDK 11.0.100" in out
        )

    def test_run_installs_no_runtime_for_the_sdk_major(
        self, csharp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        assert not any("--runtime" in command for command, _ in runner.calls)
        assert "Installed the" not in capsys.readouterr().out

    def test_run_ignores_projects_under_the_framework(self, csharp_repo: Path) -> None:
        track(
            csharp_repo,
            {
                "framework/tool/Tool.csproj": project_with("<TargetFramework>net8.0</TargetFramework>"),
                "framework/Directory.Build.props": project_with("<TargetFramework>net9.0</TargetFramework>"),
            },
        )  # fmt: skip
        runner = FakeRunner()
        assert job.main(["run"], runner) == 0
        assert not any("--runtime" in command for command, _ in runner.calls)

    @pytest.mark.parametrize("runtime", ["dotnet", "aspnetcore"])
    def test_a_failed_runtime_install_is_red_and_names_the_channel(
        self, csharp_repo: Path, runtime: str, capsys: pytest.CaptureFixture[str]
    ) -> None:
        runtime_repo(csharp_repo)
        runner = FakeRunner(failing_arguments=(runtime, "10.0"))
        assert job.main(["run"], runner) == 1
        assert (
            f"::error::[csharp-tests] the install of the {runtime} runtime 10.0 failed (exit code 1)."
            in capsys.readouterr().out
        )
        assert not any(command[1:2] == ["collect"] for command, _ in runner.calls)


# --- publish --------------------------------------------------------------------------------


@pytest.fixture()
def remote(tmp_path: Path) -> Path:
    path = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", str(path)], check=True)
    return path


@pytest.fixture()
def checkout(
    repo: Path, remote: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Path:
    """The repository with origin, coverage files ready and as the working directory."""
    git("remote", "add", "origin", str(remote), cwd=repo)
    git("push", "-q", "origin", "main", cwd=repo)
    files = tmp_path / "coverage-files"
    write(files, "coverage.xml", REPORT)
    write(files, "coverage.md", "# C# coverage\n")
    write(files, "coverage.svg", "<svg/>\n")
    monkeypatch.setenv("CSHARP_COVERAGE_DIR", str(files))
    monkeypatch.chdir(repo)
    return repo


def remote_files(remote: Path, branch: str = "coverage") -> list[str]:
    return sorted(
        git(
            "--git-dir", str(remote), "ls-tree", "-r", "--name-only", branch, cwd=remote
        ).split()
    )


def remote_head(remote: Path, branch: str = "coverage") -> str:
    result = subprocess.run(
        ["git", "--git-dir", str(remote), "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}"],
        text=True, capture_output=True, check=False,
    )  # fmt: skip
    return result.stdout.strip()


def worktrees(repo: Path) -> int:
    return git("worktree", "list", "--porcelain", cwd=repo).count("worktree ")


def push_branch(
    tmp_path: Path, remote: Path, files: Mapping[str, str], branch: str = "coverage"
) -> None:
    """Push a commit to the branch from another clone, as another run would."""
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


class TestPublish:
    def test_publish_creates_an_orphan_branch_with_the_three_files(
        self, checkout: Path, remote: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(["publish"]) == 0
        assert remote_files(remote) == sorted(job.COVERAGE_FILES)
        assert (
            git("--git-dir", str(remote), "rev-list", "--count", "coverage", cwd=remote)
            == "1"
        )
        author = git(
            "--git-dir",
            str(remote),
            "log",
            "-1",
            "--format=%an <%ae>|%cn",
            "coverage",
            cwd=remote,
        )
        assert author == "csharp-coverage <csharp-coverage@invalid>|csharp-coverage"
        assert (
            "published the coverage to the branch coverage" in capsys.readouterr().out
        )
        assert worktrees(checkout) == 1

    def test_publish_with_the_same_files_commits_nothing(
        self, checkout: Path, remote: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(["publish"]) == 0
        head = remote_head(remote)
        assert job.main(["publish"]) == 0
        assert remote_head(remote) == head
        assert "Coverage is current; nothing to commit." in capsys.readouterr().out
        assert worktrees(checkout) == 1

    def test_publish_with_changed_files_adds_one_commit(
        self, checkout: Path, remote: Path, tmp_path: Path
    ) -> None:
        assert job.main(["publish"]) == 0
        write(tmp_path / "coverage-files", "coverage.md", "# C# coverage\n\nchanged\n")
        assert job.main(["publish"]) == 0
        assert (
            git("--git-dir", str(remote), "rev-list", "--count", "coverage", cwd=remote)
            == "2"
        )
        assert git(
            "--git-dir", str(remote), "show", "coverage:coverage.md", cwd=remote
        ).endswith("changed")

    def test_a_branch_with_a_foreign_file_is_refused_and_nothing_is_pushed(
        self,
        checkout: Path,
        remote: Path,
        tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        push_branch(tmp_path, remote, {"coverage.md": "old\n", "notes.txt": "mine\n"})
        head = remote_head(remote)
        assert job.main(["publish"]) == 1
        out = capsys.readouterr().out
        assert (
            "::error::[csharp-tests] the branch 'coverage' holds files other than"
            in out
        )
        assert "(notes.txt)" in out
        assert remote_head(remote) == head
        assert worktrees(checkout) == 1

    def test_a_rejected_push_is_fetched_again_and_retried_once(
        self,
        checkout: Path,
        remote: Path,
        tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        push_branch(tmp_path, remote, {"coverage.md": "old\n"})
        pushes: list[int] = []

        def racing(command: Sequence[str], **options: object) -> object:
            if "push" in command:
                if not pushes:
                    # another run publishes between this run's fetch and its push
                    push_branch(
                        tmp_path, remote, {"coverage.svg": "<svg>other</svg>\n"}
                    )
                pushes.append(1)
            return job.run_command(command, **options)

        assert job.main(["publish"], racing) == 0
        assert len(pushes) == 2
        assert (
            "was rejected; fetching it again and retrying once"
            in capsys.readouterr().out
        )
        assert remote_files(remote) == sorted(job.COVERAGE_FILES)
        assert (
            git("--git-dir", str(remote), "show", "coverage:coverage.svg", cwd=remote)
            == "<svg/>"
        )
        assert (
            git("--git-dir", str(remote), "rev-list", "--count", "coverage", cwd=remote)
            == "3"
        )

    def test_two_rejected_pushes_are_red(
        self, checkout: Path, remote: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        def rejecting(command: Sequence[str], **options: object) -> object:
            if "push" in command:
                return job.CommandResult(
                    1, "", "! [rejected] https://user:secret-token@host/repo.git"
                )
            return job.run_command(command, **options)

        assert job.main(["publish"], rejecting) == 1
        out = capsys.readouterr().out
        assert "::error::[csharp-tests] the push to 'coverage' failed 2 times" in out
        assert "secret-token" not in out
        assert remote_head(remote) == ""
        assert worktrees(checkout) == 1

    @pytest.mark.parametrize(
        ("branch", "message"),
        [
            ("main", "must not be a default branch"),
            ("master", "must not be a default branch"),
            ("HEAD", "must not be a default branch"),
            ("", "must not be a default branch"),
            ("a b", "is not a valid branch name"),
            ("x..y", "is not a valid branch name"),
            ("-coverage", "is not a valid branch name"),
        ],
    )
    def test_a_refused_branch_name_writes_nothing(
        self,
        checkout: Path,
        remote: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
        branch: str,
        message: str,
    ) -> None:
        monkeypatch.setenv("COVERAGE_BRANCH", branch)
        main_head = remote_head(remote, "main")
        assert job.main(["publish"]) == 1
        assert message in capsys.readouterr().out
        assert remote_head(remote, "main") == main_head
        assert git(
            "--git-dir", str(remote), "branch", "--list", cwd=remote
        ).split() == ["main"]

    def test_publish_uses_the_configured_branch(
        self, checkout: Path, remote: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("COVERAGE_BRANCH", "csharp/coverage")
        assert job.main(["publish"]) == 0
        assert remote_files(remote, "csharp/coverage") == sorted(job.COVERAGE_FILES)

    def test_publish_without_the_files_is_red(
        self, checkout: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        (tmp_path / "coverage-files" / "coverage.svg").unlink()
        assert job.main(["publish"]) == 1
        assert "coverage.svg missing in" in capsys.readouterr().out


# --- detect-format and format (ADR-0021) -----------------------------------------------------


def detect_format_in(root: Path, capsys: pytest.CaptureFixture[str]) -> tuple[int, str]:
    code = job.detect_format(job.run_command, root)
    return code, capsys.readouterr().out


class TestDetectFormat:
    def test_detect_format_is_false_without_csharp(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code, out = detect_format_in(repo, capsys)
        assert (code, out.strip()) == (0, "csharp_format=false")

    @pytest.mark.parametrize("name", ["App.sln", "App.slnx", "src/App/App.csproj"])
    def test_detect_format_is_true_with_a_solution_or_project(
        self, repo: Path, name: str, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {name: PORTABLE_PROJECT})
        code, out = detect_format_in(repo, capsys)
        assert (code, out.strip()) == (0, "csharp_format=true")

    def test_the_format_opt_out_file_turns_off_only_the_format_check(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {"App.slnx": "", ".csharp-format-off": "Formatted by the vendor\nmore\n"})
        _, out = detect_format_in(repo, capsys)
        assert (
            "::notice::[csharp-format] not checked: .csharp-format-off says 'Formatted by the vendor'."
            in out
        )
        assert out.splitlines()[-1] == "csharp_format=false"
        _, tests_out = detect_in(repo, capsys)
        assert tests_out.strip() == "csharp=true"

    def test_the_tests_opt_out_file_turns_off_the_format_check_without_a_message(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {"App.slnx": "", ".csharp-tests-off": "Not built here\n"})
        _, out = detect_format_in(repo, capsys)
        assert out.strip() == "csharp_format=false"

    def test_a_format_opt_out_without_csharp_says_nothing(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {".csharp-format-off": "why\n"})
        _, out = detect_format_in(repo, capsys)
        assert out.strip() == "csharp_format=false"

    def test_detect_format_repeats_no_warning_of_detect(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {"src/App/App.csproj": WINDOWS_PROJECT})
        _, out = detect_format_in(repo, capsys)
        assert out.strip() == "csharp_format=false"

    def test_detect_format_appends_to_github_output(
        self,
        repo: Path,
        tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        output = write(tmp_path, "output.txt", "csharp=true\n")
        monkeypatch.setenv("GITHUB_OUTPUT", str(output))
        track(repo, {"App.slnx": ""})
        detect_format_in(repo, capsys)
        assert output.read_bytes() == b"csharp=true\ncsharp_format=true\n"

    def test_detect_format_never_fails_outside_a_repository(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        plain = tmp_path / "plain"
        plain.mkdir()
        code, out = detect_format_in(plain, capsys)
        assert (code, out.strip()) == (0, "csharp_format=false")


class FormatRunner(FakeRunner):
    """Stands in for curl, bash and dotnet; dotnet format ends with format_code."""

    def __init__(self, format_code: int = 0, failing: str = "") -> None:
        super().__init__(failing=failing)
        self.format_code = format_code

    def __call__(
        self,
        command: Sequence[str],
        *,
        cwd: Path | None = None,
        env: Mapping[str, str] | None = None,
        capture: bool = False,
    ) -> object:
        result = super().__call__(command, cwd=cwd, env=env, capture=capture)
        if command[1:2] == ["format"] and not self.failing:
            return job.CommandResult(self.format_code)
        return result


class TestFormat:
    def test_format_installs_the_pinned_sdk_and_checks_the_target(
        self, csharp_repo: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        runner = FormatRunner()
        assert job.main(["format"], runner) == 0
        work = tmp_path / "runner-temp" / "csharp-tests"
        assert runner.command("bash")[2:] == [
            "--version", "10.0.405", "--install-dir", str(work / "dotnet"), "--no-path",
        ]  # fmt: skip
        assert runner.command("dotnet") == [
            str(work / "dotnet" / "dotnet"), "format", "Calc.slnx", "--verify-no-changes",
        ]  # fmt: skip
        environment = runner.environment("format")
        assert environment["DOTNET_ROOT"] == str(work / "dotnet")
        out = capsys.readouterr().out
        assert "Checking the formatting of Calc.slnx with the .NET SDK 10.0.405." in out
        assert "::notice::[csharp-format] 'Calc.slnx' is formatted as its .editorconfig asks." in out

    def test_format_installs_no_runtime_and_no_coverage_tool(self, csharp_repo: Path) -> None:
        track(
            csharp_repo,
            {"global.json": '{"sdk": {"version": "11.0.100"}}', "src/Old/Old.csproj": PORTABLE_PROJECT},
        )
        runner = FormatRunner()
        assert job.main(["format"], runner) == 0
        programs = [Path(command[0]).name for command, _ in runner.calls]
        assert programs == ["curl", "bash", "dotnet"]
        assert runner.command("bash")[3] == "11.0.100"

    def test_format_uses_the_configured_target(self, csharp_repo: Path) -> None:
        track(csharp_repo, {".csharp-tests-project": "src/Calc/Calc.csproj\n"})
        runner = FormatRunner()
        assert job.main(["format"], runner) == 0
        assert runner.command("dotnet")[2] == "src/Calc/Calc.csproj"

    def test_unformatted_code_is_red_and_says_what_to_run(
        self, csharp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(["format"], FormatRunner(format_code=2)) == 1
        out = capsys.readouterr().out
        assert (
            "::error::[csharp-format] 'Calc.slnx' is not formatted as its .editorconfig asks "
            "(exit code 2); the files and lines are in the output above. Run "
            "'dotnet format Calc.slnx' and commit the result."
        ) in out
        assert "is formatted as" not in out

    def test_a_failed_sdk_install_is_red(
        self, csharp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        runner = FormatRunner(failing="bash")
        assert job.main(["format"], runner) == 1
        assert "::error::[csharp-format]" in capsys.readouterr().out
        assert not any(command[1:2] == ["format"] for command, _ in runner.calls)

    def test_no_single_target_is_red_and_names_the_candidates(
        self, csharp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(csharp_repo, {"Other.slnx": "<Solution />\n"})
        assert job.main(["format"], FormatRunner()) == 1
        out = capsys.readouterr().out
        assert "::error::[csharp-format] no single solution or project to test" in out

    def test_the_format_command_line_holds_no_token(
        self, csharp_repo: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("GITHUB_TOKEN", "secret-value-1234")
        runner = FormatRunner()
        assert job.main(["format"], runner) == 0
        for command, _ in runner.calls:
            assert not any("secret-value-1234" in part for part in command)


# --- supply chain ---------------------------------------------------------------------------


def detect_supply_chain_in(root: Path, capsys: pytest.CaptureFixture[str]) -> tuple[int, str]:
    code = job.detect_supply_chain(job.run_command, root)
    return code, capsys.readouterr().out


class TestDetectSupplyChain:
    def test_detect_supply_chain_is_false_without_csharp(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code, out = detect_supply_chain_in(repo, capsys)
        assert (code, out.strip()) == (0, "csharp_supply_chain=false")

    @pytest.mark.parametrize("name", ["App.sln", "App.slnx", "src/App/App.csproj"])
    def test_detect_supply_chain_is_true_with_a_solution_or_project(
        self, repo: Path, name: str, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {name: PORTABLE_PROJECT})
        code, out = detect_supply_chain_in(repo, capsys)
        assert (code, out.strip()) == (0, "csharp_supply_chain=true")

    def test_the_supply_chain_opt_out_file_turns_off_only_this_check(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {"App.slnx": "", ".csharp-supply-chain-off": "Scanned elsewhere\nmore\n"})
        _, out = detect_supply_chain_in(repo, capsys)
        assert (
            "::notice::[csharp-supply-chain] not checked: .csharp-supply-chain-off says "
            "'Scanned elsewhere'."
        ) in out
        assert out.splitlines()[-1] == "csharp_supply_chain=false"
        _, tests_out = detect_in(repo, capsys)
        assert tests_out.strip() == "csharp=true"
        _, format_out = detect_format_in(repo, capsys)
        assert format_out.strip() == "csharp_format=true"

    def test_the_tests_opt_out_file_turns_off_this_check_without_a_message(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {"App.slnx": "", ".csharp-tests-off": "Not built here\n"})
        _, out = detect_supply_chain_in(repo, capsys)
        assert out.strip() == "csharp_supply_chain=false"

    def test_the_format_opt_out_file_does_not_turn_off_this_check(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {"App.slnx": "", ".csharp-format-off": "why\n"})
        _, out = detect_supply_chain_in(repo, capsys)
        assert out.strip() == "csharp_supply_chain=true"

    def test_detect_supply_chain_repeats_no_warning_of_detect(
        self, repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(repo, {"src/App/App.csproj": WINDOWS_PROJECT})
        _, out = detect_supply_chain_in(repo, capsys)
        assert out.strip() == "csharp_supply_chain=false"

    def test_detect_supply_chain_appends_to_github_output(
        self,
        repo: Path,
        tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        output = write(tmp_path, "output.txt", "csharp=true\ncsharp_format=true\n")
        monkeypatch.setenv("GITHUB_OUTPUT", str(output))
        track(repo, {"App.slnx": ""})
        detect_supply_chain_in(repo, capsys)
        assert output.read_bytes() == (
            b"csharp=true\ncsharp_format=true\ncsharp_supply_chain=true\n"
        )

    def test_detect_supply_chain_never_fails_outside_a_repository(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        plain = tmp_path / "plain"
        plain.mkdir()
        code, out = detect_supply_chain_in(plain, capsys)
        assert (code, out.strip()) == (0, "csharp_supply_chain=false")


CLEAN_REPORT = json.dumps(
    {
        "version": 1,
        "parameters": "--vulnerable --include-transitive",
        "projects": [{"path": "/somewhere/src/Calc/Calc.csproj"}],
    }
)


def vulnerable_report(root: Path) -> str:
    """A report with one direct and one transitive vulnerable package, as dotnet 10 writes it."""
    return json.dumps(
        {
            "version": 1,
            "parameters": "--vulnerable --include-transitive",
            "projects": [
                {
                    "path": (root / "src" / "Calc" / "Calc.csproj").as_posix(),
                    "frameworks": [
                        {
                            "framework": "net10.0",
                            "topLevelPackages": [
                                {
                                    "id": "Newtonsoft.Json",
                                    "requestedVersion": "12.0.1",
                                    "resolvedVersion": "12.0.1",
                                    "vulnerabilities": [
                                        {
                                            "severity": "High",
                                            "advisoryurl": "https://github.com/advisories/GHSA-5crp-9r3c-p9vr",
                                        }
                                    ],
                                }
                            ],
                            "transitivePackages": [
                                {
                                    "id": "System.Text.Json",
                                    "resolvedVersion": "8.0.4",
                                    "vulnerabilities": [
                                        {
                                            "severity": "High",
                                            "advisoryurl": "https://github.com/advisories/GHSA-8g4q-xg66-9fp4",
                                        }
                                    ],
                                }
                            ],
                        }
                    ],
                }
            ],
        }
    )


class SupplyChainRunner(FakeRunner):
    """Stands in for curl, bash, dotnet and CycloneDX; each step ends as the test says."""

    def __init__(
        self,
        restore_code: int = 0,
        report: str = CLEAN_REPORT,
        list_code: int = 0,
        sbom_code: int = 0,
        writes_sbom: bool = True,
        failing: str = "",
    ) -> None:
        super().__init__(failing=failing)
        self.restore_code = restore_code
        self.vulnerable_report = report
        self.list_code = list_code
        self.sbom_code = sbom_code
        self.writes_sbom = writes_sbom

    def __call__(
        self,
        command: Sequence[str],
        *,
        cwd: Path | None = None,
        env: Mapping[str, str] | None = None,
        capture: bool = False,
    ) -> object:
        result = super().__call__(command, cwd=cwd, env=env, capture=capture)
        if command[0] == "git" or self.failing:
            return result
        if command[1:2] == ["restore"]:
            return job.CommandResult(self.restore_code)
        if command[1:2] == ["list"]:
            return job.CommandResult(self.list_code, self.vulnerable_report, "")
        if Path(command[0]).name == "dotnet-CycloneDX":
            if self.writes_sbom and self.sbom_code == 0:
                output = Path(command[command.index("--output") + 1])
                (output / "bom.json").write_text('{"bomFormat": "CycloneDX"}', encoding="utf-8")
            return job.CommandResult(self.sbom_code)
        return result

    def named(self, program: str, argument: str) -> list[str]:
        return next(
            command
            for command, _ in self.calls
            if Path(command[0]).name == program and argument in command
        )


class TestSupplyChain:
    def test_supply_chain_restores_writes_the_sbom_and_scans(
        self, csharp_repo: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        runner = SupplyChainRunner()
        assert job.main(["supply-chain"], runner) == 0
        work = tmp_path / "runner-temp" / "csharp-tests"
        dotnet = str(work / "dotnet" / "dotnet")
        sbom = tmp_path / "runner-temp" / "csharp-supply-chain"
        assert runner.command("bash")[2:] == [
            "--version", "10.0.405", "--install-dir", str(work / "dotnet"), "--no-path",
        ]  # fmt: skip
        assert runner.named("dotnet", "restore") == [dotnet, "restore", "Calc.slnx"]
        assert runner.named("dotnet", "install") == [
            dotnet, "tool", "install", "CycloneDX", "--version", "6.3.2",
            "--tool-path", str(work / "tools"),
        ]  # fmt: skip
        assert runner.named("dotnet-CycloneDX", "Calc.slnx") == [
            str(work / "tools" / "dotnet-CycloneDX"), "Calc.slnx", "--exclude-test-projects",
            "--output", str(sbom), "--filename", "bom.json", "--output-format", "Json",
        ]  # fmt: skip
        assert runner.named("dotnet", "list") == [
            dotnet, "list", "Calc.slnx", "package", "--vulnerable", "--include-transitive",
            "--format", "json", "--output-version", "1",
        ]  # fmt: skip
        programs = [
            Path(command[0]).name + (" " + command[1] if len(command) > 1 else "")
            for command, _ in runner.calls
        ]
        restore_at = programs.index("dotnet restore")
        assert restore_at < programs.index("dotnet-CycloneDX Calc.slnx") < programs.index("dotnet list")
        assert (sbom / "bom.json").is_file()
        out = capsys.readouterr().out
        assert "Checking the supply chain of Calc.slnx with the .NET SDK 10.0.405." in out
        assert (
            "::notice::[csharp-supply-chain] no packages.lock.json is tracked, so the restore of "
            "'Calc.slnx' checks no lock file."
        ) in out
        assert (
            "::notice::[csharp-supply-chain] 'Calc.slnx' has no package with a known "
            "vulnerability; its SBOM is kept as the artifact sbom."
        ) in out

    def test_a_tracked_lock_file_makes_the_restore_locked(
        self, csharp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(csharp_repo, {"src/Calc/packages.lock.json": "{}"})
        runner = SupplyChainRunner()
        assert job.main(["supply-chain"], runner) == 0
        assert runner.named("dotnet", "restore")[-1] == "--locked-mode"
        assert "checks no lock file" not in capsys.readouterr().out

    def test_an_out_of_date_lock_file_is_red_and_says_what_to_run(
        self, csharp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(csharp_repo, {"src/Calc/packages.lock.json": "{}"})
        runner = SupplyChainRunner(restore_code=1)
        assert job.main(["supply-chain"], runner) == 1
        out = capsys.readouterr().out
        assert (
            "::error::[csharp-supply-chain] the restore of 'Calc.slnx' in locked mode failed "
            "(exit code 1)"
        ) in out
        assert "Run 'dotnet restore Calc.slnx --force-evaluate' and commit the lock files." in out
        assert not any(Path(command[0]).name == "dotnet-CycloneDX" for command, _ in runner.calls)

    def test_a_failed_plain_restore_is_red(
        self, csharp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(["supply-chain"], SupplyChainRunner(restore_code=1)) == 1
        out = capsys.readouterr().out
        assert "::error::[csharp-supply-chain] the restore of 'Calc.slnx' failed (exit code 1)" in out
        assert "--force-evaluate" not in out

    def test_a_vulnerable_package_is_red_and_named(
        self, csharp_repo: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        runner = SupplyChainRunner(report=vulnerable_report(csharp_repo))
        assert job.main(["supply-chain"], runner) == 1
        out = capsys.readouterr().out
        assert (
            "::error::[csharp-supply-chain] src/Calc/Calc.csproj (net10.0): Newtonsoft.Json 12.0.1 "
            "has a known High vulnerability, https://github.com/advisories/GHSA-5crp-9r3c-p9vr"
        ) in out
        assert (
            "::error::[csharp-supply-chain] src/Calc/Calc.csproj (net10.0): System.Text.Json 8.0.4 "
            "has a known High vulnerability, https://github.com/advisories/GHSA-8g4q-xg66-9fp4"
        ) in out
        assert (
            "::error::[csharp-supply-chain] 2 known vulnerabilities in the packages of 'Calc.slnx'"
        ) in out
        assert "has no package with a known vulnerability" not in out
        assert (tmp_path / "runner-temp" / "csharp-supply-chain" / "bom.json").is_file()

    def test_the_exit_code_of_the_scan_is_not_trusted(self, csharp_repo: Path) -> None:
        runner = SupplyChainRunner(report=vulnerable_report(csharp_repo), list_code=0)
        assert job.main(["supply-chain"], runner) == 1

    @pytest.mark.parametrize(
        ("report", "message"),
        [
            ("Project `Calc` has no vulnerable packages", "is not JSON"),
            ('{"version": 2, "projects": []}', "is not of version 1"),
            ("[]", "is not of version 1"),
            (
                '{"version": 1, "problems": [{"level": "error", "text": "No assets file"}]}',
                "names an error: No assets file",
            ),
        ],
    )
    def test_a_report_that_cannot_be_read_is_red(
        self,
        csharp_repo: Path,
        report: str,
        message: str,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        assert job.main(["supply-chain"], SupplyChainRunner(report=report)) == 1
        assert message in capsys.readouterr().out

    def test_a_warning_of_the_report_is_printed_and_stays_green(
        self, csharp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        report = '{"version": 1, "problems": [{"level": "warning", "text": "Source is slow"}]}'
        assert job.main(["supply-chain"], SupplyChainRunner(report=report)) == 0
        assert "::warning::[csharp-supply-chain] Source is slow" in capsys.readouterr().out

    def test_a_failed_scan_command_is_red(
        self, csharp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        assert job.main(["supply-chain"], SupplyChainRunner(list_code=1)) == 1
        assert (
            "::error::[csharp-supply-chain] dotnet list package --vulnerable could not read "
            "'Calc.slnx' (exit code 1)."
        ) in capsys.readouterr().out

    @pytest.mark.parametrize(("sbom_code", "writes"), [(1, True), (0, False)])
    def test_a_missing_sbom_is_red(
        self,
        csharp_repo: Path,
        sbom_code: int,
        writes: bool,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        runner = SupplyChainRunner(sbom_code=sbom_code, writes_sbom=writes)
        assert job.main(["supply-chain"], runner) == 1
        assert "SBOM of 'Calc.slnx'" in capsys.readouterr().out
        assert not any(command[1:2] == ["list"] for command, _ in runner.calls)

    def test_an_old_sbom_is_not_kept(self, csharp_repo: Path, tmp_path: Path) -> None:
        old = write(tmp_path / "runner-temp" / "csharp-supply-chain", "bom.json", "old")
        assert job.main(["supply-chain"], SupplyChainRunner(writes_sbom=False)) == 1
        assert not old.exists()

    def test_the_sbom_folder_can_be_set(
        self, csharp_repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("CSHARP_SBOM_DIR", str(tmp_path / "sbom"))
        assert job.main(["supply-chain"], SupplyChainRunner()) == 0
        assert (tmp_path / "sbom" / "bom.json").is_file()

    def test_supply_chain_uses_the_configured_target_and_sdk(self, csharp_repo: Path) -> None:
        track(
            csharp_repo,
            {
                ".csharp-tests-project": "src/Calc/Calc.csproj\n",
                "global.json": '{"sdk": {"version": "11.0.100"}}',
            },
        )
        runner = SupplyChainRunner()
        assert job.main(["supply-chain"], runner) == 0
        assert runner.named("dotnet", "restore")[2] == "src/Calc/Calc.csproj"
        assert runner.command("bash")[3] == "11.0.100"

    def test_a_failed_sdk_install_is_red(
        self, csharp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        runner = SupplyChainRunner(failing="bash")
        assert job.main(["supply-chain"], runner) == 1
        assert "::error::[csharp-supply-chain]" in capsys.readouterr().out
        assert not any(command[1:2] == ["restore"] for command, _ in runner.calls)

    def test_no_command_line_holds_a_token(
        self, csharp_repo: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("GITHUB_TOKEN", "secret-value-1234")
        runner = SupplyChainRunner()
        assert job.main(["supply-chain"], runner) == 0
        for command, _ in runner.calls:
            assert not any("secret-value-1234" in part for part in command)


MIXED_PROJECT = (
    '<Project Sdk="Microsoft.NET.Sdk">\n'
    "  <PropertyGroup><TargetFrameworks>net10.0;net10.0-windows</TargetFrameworks></PropertyGroup>\n"
    "</Project>\n"
)
NO_FRAMEWORK_PROJECT = '<Project Sdk="Microsoft.NET.Sdk" />\n'
WINDOWS_BUILD_PROPS = (
    "<Project>\n"
    "  <PropertyGroup><TargetFramework>net10.0-windows10.0.19041.0</TargetFramework></PropertyGroup>\n"
    "</Project>\n"
)
APP_SLNX = (
    "<Solution>\n"
    '  <Folder Name="/src/">\n'
    '    <Project Path="src/Calc/Calc.csproj" />\n'
    '    <Project Path="src\\App\\App.csproj" />\n'
    "  </Folder>\n"
    '  <Project Path="../Outside/Outside.csproj" />\n'
    "</Solution>\n"
)
APP_SLN = (
    "Microsoft Visual Studio Solution File, Format Version 12.00\n"
    'Project("{FAE04EC0-301F-11D3-BF4B-00C04F79EFBC}") = "Calc", "src\\Calc\\Calc.csproj", "{1}"\n'
    "EndProject\n"
    'Project("{2150E333-8FDC-42A3-9474-1A3956D46DE8}") = "src", "src", "{2}"\n'
    "EndProject\n"
    'Project("{FAE04EC0-301F-11D3-BF4B-00C04F79EFBC}") = "App", "src\\App\\App.csproj", "{3}"\n'
    "EndProject\n"
    'Project("{FAE04EC0-301F-11D3-BF4B-00C04F79EFBC}") = "Other", "C:\\work\\O.csproj", "{4}"\n'
    "EndProject\n"
)


class TestSupplyChainTarget:
    def test_without_the_file_the_target_of_the_tests_is_checked(self, tmp_path: Path) -> None:
        write(tmp_path, "Portable.slnx", "<Solution />\n")
        write(tmp_path, ".csharp-tests-project", "Portable.slnx\n")
        assert job.supply_chain_target(tmp_path, ["Portable.slnx", "App.slnx"]) == "Portable.slnx"

    def test_the_file_names_the_target_of_the_supply_chain_alone(self, tmp_path: Path) -> None:
        write(tmp_path, "Portable.slnx", "<Solution />\n")
        write(tmp_path, "App.slnx", "<Solution />\n")
        write(tmp_path, ".csharp-tests-project", "Portable.slnx\n")
        write(tmp_path, ".csharp-supply-chain-project", "\nApp.slnx\n")
        files = ["Portable.slnx", "App.slnx"]
        assert job.supply_chain_target(tmp_path, files) == "App.slnx"
        assert job.choose_target(tmp_path, files) == "Portable.slnx"

    def test_the_file_needs_no_tests_project_file(self, tmp_path: Path) -> None:
        write(tmp_path, "src/App/App.csproj", WINDOWS_PROJECT)
        write(tmp_path, ".csharp-supply-chain-project", "src/App/App.csproj\n")
        assert (
            job.supply_chain_target(tmp_path, ["A.sln", "B.sln"]) == "src/App/App.csproj"
        )

    @pytest.mark.parametrize(
        "target", ["/etc/App.csproj", "../App.csproj", "src/../../App.csproj", ""]
    )
    def test_a_path_outside_the_repository_is_refused_and_names_the_file(
        self, tmp_path: Path, target: str
    ) -> None:
        write(tmp_path, ".csharp-supply-chain-project", target + "\n")
        with pytest.raises(
            job.JobError,
            match=r"\.csharp-supply-chain-project must name a relative path",
        ):
            job.supply_chain_target(tmp_path, ["App.sln"])

    def test_a_path_that_does_not_exist_is_refused_and_names_the_file(
        self, tmp_path: Path
    ) -> None:
        write(tmp_path, ".csharp-supply-chain-project", "Missing.slnx\n")
        with pytest.raises(
            job.JobError,
            match=r"\.csharp-supply-chain-project names 'Missing.slnx', which does not exist",
        ):
            job.supply_chain_target(tmp_path, ["App.sln"])


class TestTargetProjects:
    def test_a_slnx_lists_its_projects_inside_the_repository(self, tmp_path: Path) -> None:
        write(tmp_path, "App.slnx", APP_SLNX)
        assert job.target_projects(tmp_path, "App.slnx", []) == [
            "src/App/App.csproj",
            "src/Calc/Calc.csproj",
        ]

    def test_the_paths_of_a_solution_are_relative_to_its_folder(self, tmp_path: Path) -> None:
        write(
            tmp_path,
            "build/App.slnx",
            '<Solution><Project Path="../src/App/App.csproj" /></Solution>',
        )
        assert job.target_projects(tmp_path, "build/App.slnx", []) == ["src/App/App.csproj"]

    def test_a_sln_lists_its_projects_and_not_its_folders_or_other_drives(self, tmp_path: Path) -> None:
        write(tmp_path, "App.sln", APP_SLN)
        assert job.target_projects(tmp_path, "App.sln", []) == [
            "src/App/App.csproj",
            "src/Calc/Calc.csproj",
        ]

    def test_a_project_is_its_own_project(self, tmp_path: Path) -> None:
        assert job.target_projects(tmp_path, "src/App/App.csproj", []) == ["src/App/App.csproj"]

    @pytest.mark.parametrize(
        ("target", "projects"),
        [("src", ["src/App/App.csproj", "src/Calc/Calc.csproj"]), (".", None)],
    )
    def test_a_folder_holds_the_tracked_projects_below_it(
        self, tmp_path: Path, target: str, projects: list[str] | None
    ) -> None:
        files = ["src/App/App.csproj", "src/Calc/Calc.csproj", "tests/T/T.csproj", "README.md"]
        expected = projects if projects is not None else files[:3]
        assert job.target_projects(tmp_path, target, files) == expected

    def test_an_unreadable_slnx_has_no_projects(self, tmp_path: Path) -> None:
        write(tmp_path, "App.slnx", "<Solution>")
        assert job.target_projects(tmp_path, "App.slnx", []) == []


class TestWindowsProjects:
    def test_the_windows_projects_of_a_solution_are_named(self, tmp_path: Path) -> None:
        write(tmp_path, "App.slnx", APP_SLNX)
        write(tmp_path, "src/App/App.csproj", WINDOWS_PROJECT)
        write(tmp_path, "src/Calc/Calc.csproj", PORTABLE_PROJECT)
        assert job.windows_projects(tmp_path, "App.slnx", []) == ["src/App/App.csproj"]

    def test_a_project_with_a_windows_framework_among_others_counts(self, tmp_path: Path) -> None:
        write(tmp_path, "src/App/App.csproj", MIXED_PROJECT)
        assert job.windows_projects(tmp_path, "src/App/App.csproj", []) == ["src/App/App.csproj"]

    def test_a_framework_set_in_a_build_file_above_counts(self, tmp_path: Path) -> None:
        write(tmp_path, "src/App/App.csproj", NO_FRAMEWORK_PROJECT)
        write(tmp_path, "src/Directory.Build.props", WINDOWS_BUILD_PROPS)
        files = ["src/App/App.csproj", "src/Directory.Build.props"]
        assert job.windows_projects(tmp_path, "src/App/App.csproj", files) == [
            "src/App/App.csproj"
        ]

    def test_a_build_file_beside_the_project_folder_does_not_count(self, tmp_path: Path) -> None:
        write(tmp_path, "src/App/App.csproj", NO_FRAMEWORK_PROJECT)
        write(tmp_path, "tools/Directory.Build.props", WINDOWS_BUILD_PROPS)
        files = ["src/App/App.csproj", "tools/Directory.Build.props"]
        assert job.windows_projects(tmp_path, "src/App/App.csproj", files) == []

    def test_a_portable_target_and_a_missing_project_have_none(self, tmp_path: Path) -> None:
        write(tmp_path, "App.slnx", APP_SLNX)
        write(tmp_path, "src/Calc/Calc.csproj", PORTABLE_PROJECT)
        assert job.windows_projects(tmp_path, "App.slnx", []) == []


def supply_chain_environments(runner: FakeRunner) -> list[Mapping[str, str]]:
    """The environments of the restore, CycloneDX and the scan, in that order."""
    found = [
        env
        for command, env in runner.calls
        if command[1:2] in (["restore"], ["list"])
        or Path(command[0]).name == "dotnet-CycloneDX"
    ]
    assert len(found) == 3
    assert all(env is not None for env in found)
    return [env for env in found if env is not None]


class TestSupplyChainOfWindowsProjects:
    @pytest.fixture()
    def winui_repo(self, csharp_repo: Path) -> Path:
        """A repository whose test target leaves out its Windows-only program."""
        track(
            csharp_repo,
            {
                "App.slnx": (
                    '<Solution><Project Path="src/Calc/Calc.csproj" />'
                    '<Project Path="src/App/App.csproj" /></Solution>\n'
                ),
                "src/App/App.csproj": WINDOWS_PROJECT,
                ".csharp-tests-project": "Calc.slnx\n",
            },
        )
        return csharp_repo

    def test_without_a_windows_project_nothing_changes(
        self, csharp_repo: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        runner = SupplyChainRunner()
        assert job.main(["supply-chain"], runner) == 0
        sdk_dir = tmp_path / "runner-temp" / "csharp-tests" / "dotnet"
        for env in supply_chain_environments(runner):
            assert "EnableWindowsTargeting" not in env
            assert env == job.dotnet_environment(sdk_dir)
        assert "target Windows" not in capsys.readouterr().out

    def test_the_named_target_with_a_windows_project_is_checked_with_windows_targeting(
        self, winui_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(winui_repo, {".csharp-supply-chain-project": "App.slnx\n"})
        runner = SupplyChainRunner()
        assert job.main(["supply-chain"], runner) == 0
        assert runner.named("dotnet", "restore")[2:] == ["App.slnx"]
        assert runner.named("dotnet-CycloneDX", "App.slnx")[1] == "App.slnx"
        assert runner.named("dotnet", "list")[2] == "App.slnx"
        for env in supply_chain_environments(runner):
            assert env["EnableWindowsTargeting"] == "true"
        out = capsys.readouterr().out
        assert "Checking the supply chain of App.slnx" in out
        assert (
            "::notice::[csharp-supply-chain] 'App.slnx' has projects that target Windows "
            "(src/App/App.csproj), so the restore, the SBOM and the scan run with "
            "EnableWindowsTargeting=true."
        ) in out

    def test_a_locked_restore_keeps_locked_mode_with_windows_targeting(
        self, winui_repo: Path
    ) -> None:
        track(
            winui_repo,
            {
                ".csharp-supply-chain-project": "App.slnx\n",
                "src/App/packages.lock.json": "{}",
            },
        )
        runner = SupplyChainRunner()
        assert job.main(["supply-chain"], runner) == 0
        assert runner.named("dotnet", "restore")[2:] == ["App.slnx", "--locked-mode"]

    def test_the_tests_and_the_format_check_keep_their_target(
        self, winui_repo: Path
    ) -> None:
        track(winui_repo, {".csharp-supply-chain-project": "App.slnx\n"})
        runner = FormatRunner()
        assert job.main(["format"], runner) == 0
        assert runner.command("dotnet")[1:3] == ["format", "Calc.slnx"]
        files = job.tracked_files(job.run_command, winui_repo)
        assert job.choose_target(winui_repo, files) == "Calc.slnx"

    def test_a_bad_file_is_red_before_anything_is_installed(
        self, winui_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(winui_repo, {".csharp-supply-chain-project": "../Other.slnx\n"})
        runner = SupplyChainRunner()
        assert job.main(["supply-chain"], runner) == 1
        assert (
            "::error::[csharp-supply-chain] .csharp-supply-chain-project must name a relative "
            "path inside the repository, not '../Other.slnx'."
        ) in capsys.readouterr().out
        assert runner.calls == []

    def test_a_windows_project_in_the_tests_target_also_gets_windows_targeting(
        self, csharp_repo: Path
    ) -> None:
        track(csharp_repo, {"src/Calc/Calc.csproj": MIXED_PROJECT, ".csharp-tests-project": "src/Calc/Calc.csproj\n"})
        runner = SupplyChainRunner()
        assert job.main(["supply-chain"], runner) == 0
        for env in supply_chain_environments(runner):
            assert env["EnableWindowsTargeting"] == "true"


class SbomInputRunner(SupplyChainRunner):
    """Keeps what the target of CycloneDX held while the tool ran, since the job removes it."""

    def __init__(self, sbom_code: int = 0) -> None:
        super().__init__(sbom_code=sbom_code)
        self.sbom_target = ""
        self.sbom_target_text = ""
        self.sbom_command: list[str] = []

    def __call__(
        self,
        command: Sequence[str],
        *,
        cwd: Path | None = None,
        env: Mapping[str, str] | None = None,
        capture: bool = False,
    ) -> object:
        if command[0] != "git" and Path(command[0]).name == "dotnet-CycloneDX":
            self.sbom_target = command[1]
            self.sbom_command = list(command)
            found = None if cwd is None else cwd / command[1]
            if found is not None and found.is_file():
                self.sbom_target_text = found.read_text(encoding="utf-8")
        return super().__call__(command, cwd=cwd, env=env, capture=capture)


XUNIT_V3_PROJECT = (
    '<Project Sdk="Microsoft.NET.Sdk">\n'
    "  <PropertyGroup><TargetFramework>net10.0</TargetFramework>"
    "<OutputType>Exe</OutputType></PropertyGroup>\n"
    '  <ItemGroup><PackageReference Include="xunit.v3" Version="4.0.4" /></ItemGroup>\n'
    "</Project>\n"
)
MARKED_TEST_PROJECT = (
    '<Project Sdk="Microsoft.NET.Sdk">\n'
    "  <PropertyGroup><TargetFramework>net10.0</TargetFramework>"
    "<IsTestProject>true</IsTestProject></PropertyGroup>\n"
    "</Project>\n"
)


class TestSbomOfShippedProjects:
    """The SBOM holds the shipped projects only (MIL-046); the restore and the scan read all."""

    @pytest.fixture()
    def shipped_repo(self, csharp_repo: Path) -> Path:
        track(
            csharp_repo,
            {
                "App.slnx": (
                    "<Solution>"
                    '<Project Path="src/Calc/Calc.csproj" />'
                    '<Folder Name="/shell/"><Project Path="src/App/App.csproj" /></Folder>'
                    '<Project Path="src/Calc.Tests/Calc.Tests.csproj" />'
                    '<Project Path="src/Marked/Marked.csproj" />'
                    '<Project Path="tests/V3Tests/V3Tests.csproj" />'
                    '<Project Path="tests/Benchmarks/Benchmarks.csproj" />'
                    "</Solution>\n"
                ),
                "src/App/App.csproj": WINDOWS_PROJECT,
                "src/Calc.Tests/Calc.Tests.csproj": TEST_PROJECT,
                "src/Marked/Marked.csproj": MARKED_TEST_PROJECT,
                "tests/V3Tests/V3Tests.csproj": XUNIT_V3_PROJECT,
                "tests/Benchmarks/Benchmarks.csproj": XUNIT_V3_PROJECT,
                ".csharp-supply-chain-project": "App.slnx\n",
            },
        )
        return csharp_repo

    def test_the_sbom_is_written_from_a_solution_of_the_shipped_projects(
        self, shipped_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        runner = SbomInputRunner()
        assert job.main(["supply-chain"], runner) == 0
        assert runner.sbom_target == "ShippedOnly.slnx"
        assert runner.sbom_command[-2:] == ["--set-name", "App"]
        assert runner.sbom_target_text == (
            "<Solution>\n"
            '  <Project Path="src/App/App.csproj" />\n'
            '  <Project Path="src/Calc/Calc.csproj" />\n'
            "</Solution>\n"
        )
        assert runner.named("dotnet", "restore")[2:] == ["App.slnx"]
        assert runner.named("dotnet", "list")[2] == "App.slnx"
        assert not (shipped_repo / "ShippedOnly.slnx").exists()
        out = capsys.readouterr().out
        assert (
            "::notice::[csharp-supply-chain] the SBOM of 'App.slnx' leaves out 4 project(s), "
            "a test project or under tests/: src/Calc.Tests/Calc.Tests.csproj, "
            "src/Marked/Marked.csproj, tests/Benchmarks/Benchmarks.csproj, "
            "tests/V3Tests/V3Tests.csproj."
        ) in out

    @pytest.mark.parametrize(
        ("target", "subject"),
        [("Old.sln", "Old"), ("sub\\My.App.slnx", "My.App"), ("src/my.tools/", "my.tools")],
    )
    def test_the_sbom_is_named_after_the_solution_or_the_folder(
        self, tmp_path: Path, target: str, subject: str
    ) -> None:
        assert job.sbom_subject(tmp_path, target) == subject

    def test_the_solution_is_removed_when_the_tool_fails(
        self, shipped_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        runner = SbomInputRunner(sbom_code=1)
        assert job.main(["supply-chain"], runner) == 1
        assert runner.sbom_target == "ShippedOnly.slnx"
        assert not (shipped_repo / "ShippedOnly.slnx").exists()
        assert "could not write the SBOM of 'App.slnx'" in capsys.readouterr().out

    def test_the_solution_is_written_next_to_the_target_with_paths_that_resolve(
        self, csharp_repo: Path
    ) -> None:
        track(
            csharp_repo,
            {
                "sub/App.slnx": (
                    '<Solution><Project Path="src/A/A.csproj" />'
                    '<Project Path="../lib/B/B.csproj" />'
                    '<Project Path="src/A.Tests/A.Tests.csproj" /></Solution>\n'
                ),
                "sub/src/A/A.csproj": PORTABLE_PROJECT,
                "sub/src/A.Tests/A.Tests.csproj": TEST_PROJECT,
                "lib/B/B.csproj": PORTABLE_PROJECT,
                ".csharp-supply-chain-project": "sub/App.slnx\n",
            },
        )
        runner = SbomInputRunner()
        assert job.main(["supply-chain"], runner) == 0
        assert runner.sbom_target == "sub/ShippedOnly.slnx"
        assert runner.sbom_command[-2:] == ["--set-name", "App"]
        assert runner.sbom_target_text == (
            "<Solution>\n"
            '  <Project Path="../lib/B/B.csproj" />\n'
            '  <Project Path="src/A/A.csproj" />\n'
            "</Solution>\n"
        )
        assert not (csharp_repo / "sub" / "ShippedOnly.slnx").exists()

    def test_an_old_sln_file_is_read_too(self, csharp_repo: Path) -> None:
        sln = (
            'Project("{FAE04EC0-301F-11D3-BF4B-00C04F79EFBC}") = "Calc", '
            '"src\\Calc\\Calc.csproj", "{11111111-1111-1111-1111-111111111111}"\nEndProject\n'
            'Project("{FAE04EC0-301F-11D3-BF4B-00C04F79EFBC}") = "V3", '
            '"tests\\V3Tests\\V3Tests.csproj", "{22222222-2222-2222-2222-222222222222}"\nEndProject\n'
            'Project("{2150E333-8FDC-42A3-9474-1A3956D46DE8}") = "tests", "tests", '
            '"{33333333-3333-3333-3333-333333333333}"\nEndProject\n'
        )
        track(
            csharp_repo,
            {
                "Old.sln": sln,
                "tests/V3Tests/V3Tests.csproj": XUNIT_V3_PROJECT,
                ".csharp-supply-chain-project": "Old.sln\n",
            },
        )
        runner = SbomInputRunner()
        assert job.main(["supply-chain"], runner) == 0
        assert runner.sbom_target == "ShippedOnly.slnx"
        assert runner.sbom_target_text == (
            '<Solution>\n  <Project Path="src/Calc/Calc.csproj" />\n</Solution>\n'
        )

    def test_a_folder_target_is_filtered_too(self, csharp_repo: Path) -> None:
        track(
            csharp_repo,
            {
                "tests/V3Tests/V3Tests.csproj": XUNIT_V3_PROJECT,
                ".csharp-supply-chain-project": ".\n",
            },
        )
        runner = SbomInputRunner()
        assert job.main(["supply-chain"], runner) == 0
        assert runner.sbom_target == "ShippedOnly.slnx"
        assert runner.sbom_command[-2:] == ["--set-name", csharp_repo.resolve().name]
        assert runner.sbom_target_text == (
            '<Solution>\n  <Project Path="src/Calc/Calc.csproj" />\n</Solution>\n'
        )

    def test_a_target_with_nothing_to_leave_out_keeps_its_command(
        self, csharp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(
            csharp_repo,
            {
                "Lib.slnx": '<Solution><Project Path="src/Calc/Calc.csproj" /></Solution>\n',
                ".csharp-supply-chain-project": "Lib.slnx\n",
            },
        )
        runner = SbomInputRunner()
        assert job.main(["supply-chain"], runner) == 0
        assert runner.sbom_target == "Lib.slnx"
        assert "--set-name" not in runner.sbom_command
        assert (
            runner.sbom_target_text
            == '<Solution><Project Path="src/Calc/Calc.csproj" /></Solution>\n'
        )
        out = capsys.readouterr().out
        assert "leaves out" not in out
        assert "::warning::" not in out

    def test_a_single_project_is_not_filtered_and_the_log_says_why(
        self, csharp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(csharp_repo, {".csharp-supply-chain-project": "src/Calc/Calc.csproj\n"})
        runner = SbomInputRunner()
        assert job.main(["supply-chain"], runner) == 0
        assert runner.sbom_target == "src/Calc/Calc.csproj"
        assert "--set-name" not in runner.sbom_command
        assert (
            "::warning::[csharp-supply-chain] the SBOM of 'src/Calc/Calc.csproj' is written for "
            "the whole target: the target is a single project, which is not filtered."
        ) in capsys.readouterr().out

    def test_a_target_of_only_test_projects_is_not_filtered_and_the_log_says_why(
        self, csharp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(
            csharp_repo,
            {
                "Tests.slnx": (
                    '<Solution><Project Path="tests/Calc.Tests/Calc.Tests.csproj" /></Solution>\n'
                ),
                ".csharp-supply-chain-project": "Tests.slnx\n",
            },
        )
        runner = SbomInputRunner()
        assert job.main(["supply-chain"], runner) == 0
        assert runner.sbom_target == "Tests.slnx"
        assert (
            "the whole target: every project of the target is a test project or under tests/."
        ) in capsys.readouterr().out

    def test_a_file_of_the_repository_is_never_overwritten(
        self, shipped_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(shipped_repo, {"ShippedOnly.slnx": "<Solution />\n"})
        runner = SbomInputRunner()
        assert job.main(["supply-chain"], runner) == 0
        assert runner.sbom_target == "App.slnx"
        assert (shipped_repo / "ShippedOnly.slnx").read_text(
            encoding="utf-8"
        ) == "<Solution />\n"
        assert "'ShippedOnly.slnx' exists already" in capsys.readouterr().out

    @pytest.mark.parametrize(
        "unread", ["src/Script/Script.fsproj", "../../Outside/Outside.csproj"]
    )
    def test_a_project_the_script_cannot_keep_stops_the_filtering(
        self, shipped_repo: Path, capsys: pytest.CaptureFixture[str], unread: str
    ) -> None:
        solution = (
            '<Solution><Project Path="src/Calc/Calc.csproj" />'
            '<Project Path="tests/V3Tests/V3Tests.csproj" />'
            f'<Project Path="{unread}" /></Solution>\n'
        )
        track(shipped_repo, {"App.slnx": solution})
        runner = SbomInputRunner()
        assert job.main(["supply-chain"], runner) == 0
        assert runner.sbom_target == "App.slnx"
        assert f"the whole target: the script does not read {unread}." in (
            capsys.readouterr().out
        )

    def test_a_solution_that_cannot_be_read_is_not_filtered_and_the_log_says_why(
        self, csharp_repo: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        track(
            csharp_repo,
            {"Bad.slnx": "<Solution", ".csharp-supply-chain-project": "Bad.slnx\n"},
        )
        runner = SbomInputRunner()
        assert job.main(["supply-chain"], runner) == 0
        assert runner.sbom_target == "Bad.slnx"
        assert "the whole target: no project of the target could be read." in (
            capsys.readouterr().out
        )

    def test_a_path_is_escaped_in_the_solution(self) -> None:
        assert job.shipped_solution_text("", ['src/R&D "x"/A.csproj']) == (
            '<Solution>\n  <Project Path="src/R&amp;D &quot;x&quot;/A.csproj" />\n'
            "</Solution>\n"
        )

    def test_a_windows_project_kept_in_the_sbom_keeps_windows_targeting(
        self, shipped_repo: Path
    ) -> None:
        runner = SbomInputRunner()
        assert job.main(["supply-chain"], runner) == 0
        for env in supply_chain_environments(runner):
            assert env["EnableWindowsTargeting"] == "true"


# --- entry point ----------------------------------------------------------------------------


@pytest.mark.parametrize("argv", [[], ["bogus"], ["run", "extra"], ["Detect"]])
def test_a_wrong_subcommand_is_a_configuration_error(
    argv: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    assert job.main(argv) == 1
    assert (
        capsys.readouterr().out.strip()
        == "::error::[configuration] usage: csharp_tests_job.py "
        "detect|run|publish|detect-format|format|detect-supply-chain|supply-chain"
    )


def test_the_script_runs_as_a_process(repo: Path) -> None:
    result = subprocess.run(
        [job.sys.executable, str(REPO_ROOT / "tools" / "csharp_tests_job.py"), "detect"],
        cwd=repo, text=True, capture_output=True, check=False,
    )  # fmt: skip
    assert (result.returncode, result.stdout.strip()) == (0, "csharp=false")
