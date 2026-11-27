import core.cli as cli_module
from core.cli import ExitSession, Palette, Session, main, process_command
from core.installer import Installer
from core.repository import RepositoryManager


def make_session(dry_run=True, assume_yes=True):
    return Session(
        palette=Palette(enabled=False),
        installer=Installer(dry_run=dry_run),
        repository=RepositoryManager(),
        assume_yes=assume_yes,
    )


def test_menu_navigation_does_not_recurse(capsys):
    session = make_session()
    category = process_command(session, "load=1", None)
    assert category == "information_gathering"

    category = process_command(session, "show", category)
    assert category == "information_gathering"

    category = process_command(session, "back", category)
    assert category is None
    assert "Information Gathering" in capsys.readouterr().out


def test_invalid_command_sets_error_status():
    session = make_session()
    process_command(session, "not-a-command", None)
    assert session.last_status == 1


def test_install_same_package_from_two_categories_is_not_ambiguous(capsys):
    status = main(["--no-color", "--dry-run", "--yes", "--install", "nmap"])
    assert status == 0
    assert "1 herramientas" in capsys.readouterr().out


def test_list_and_search_are_non_interactive(capsys):
    assert main(["--no-color", "--list"]) == 0
    assert "Information Gathering" in capsys.readouterr().out

    assert main(["--no-color", "--search", "sqlmap"]) == 0
    assert "Web Applications" in capsys.readouterr().out


def test_exit_command_raises_exit_session():
    session = make_session()
    try:
        process_command(session, "exit", None)
    except ExitSession:
        return
    raise AssertionError("exit should raise ExitSession")


def test_explicit_repo_add_is_not_cleaned_up(monkeypatch):
    calls = []

    class FakeRepository:
        def add(self):
            calls.append("add")
            return 0

        def remove(self):
            calls.append("remove")
            return 0

        def is_installed(self):
            return True

        def status(self):
            return True

        def update(self):
            return 0

    monkeypatch.setattr(cli_module, "RepositoryManager", FakeRepository)
    assert main(["--repo", "add"]) == 0
    assert calls == ["add"]
