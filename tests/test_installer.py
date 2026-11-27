import subprocess

from core.categories import Tool
from core.installer import Installer


def fake_runner(calls):
    def run(command, **_kwargs):
        calls.append(list(command))
        return subprocess.CompletedProcess(command, 0, stdout="", stderr="")

    return run


def test_packages_are_deduplicated_in_order():
    assert Installer.unique_packages(["nmap", "sqlmap", "nmap", "", "sqlmap"]) == [
        "nmap",
        "sqlmap",
    ]


def test_install_uses_argv_list_without_shell():
    calls = []
    installer = Installer(runner=fake_runner(calls))

    assert installer.install_packages(["nmap", "sqlmap"]) == 0
    assert calls == [["apt-get", "install", "-y", "nmap", "sqlmap"]]


def test_dry_run_does_not_execute_anything(capsys):
    calls = []
    installer = Installer(runner=fake_runner(calls), dry_run=True)

    assert installer.install_packages(["nmap"]) == 0
    assert calls == []
    assert "[dry-run]" in capsys.readouterr().out


def test_git_tool_is_cloned_into_tools_dir(tmp_path, capsys):
    calls = []
    installer = Installer(runner=fake_runner(calls), tools_dir=tmp_path)
    tool = Tool("Commix", url="https://github.com/commixproject/commix.git", kind="git")

    assert installer.clone_tool(tool) == 0
    assert calls[0][:3] == ["git", "clone", "--depth"]
    assert calls[0][-1] == str(tmp_path / "commix")
    assert calls[0][-2].endswith("commix.git")
