import subprocess

from core import repository as repo_module
from core.repository import RepositoryManager


def fake_runner(calls):
    def run(command, **_kwargs):
        calls.append(list(command))
        return subprocess.CompletedProcess(command, 0, stdout="ED444FF07D8D0BF6", stderr="")

    return run


def make_manager(tmp_path, calls):
    manager = RepositoryManager(
        sources=tmp_path / "sources.list.d" / "katoolin.sources",
        preferences=tmp_path / "preferences.d" / "katoolin",
        keyring=tmp_path / "keyrings" / "katoolin.gpg",
        runner=fake_runner(calls),
    )
    manager._install_key = lambda: None
    return manager


def test_add_writes_own_files_and_does_not_touch_sources_list(tmp_path, monkeypatch):
    monkeypatch.setattr(repo_module.os, "geteuid", lambda: 0, raising=False)
    calls = []
    manager = make_manager(tmp_path, calls)
    original = tmp_path / "sources.list"
    original.write_text("deb http://example.test stable main\n")

    assert manager.add() == 0
    assert manager.is_installed()
    assert "Signed-By:" in manager.sources.read_text()
    assert "Pin-Priority: 100" in manager.preferences.read_text()
    assert original.read_text() == "deb http://example.test stable main\n"
    assert any(command[:2] == ["apt-get", "update"] for command in calls)


def test_remove_deletes_only_katoolin_files(tmp_path, monkeypatch):
    monkeypatch.setattr(repo_module.os, "geteuid", lambda: 0, raising=False)
    manager = make_manager(tmp_path, [])
    manager.add()
    manager.keyring.parent.mkdir(parents=True, exist_ok=True)
    for path in (manager.sources, manager.preferences, manager.keyring):
        path.write_text("x")

    assert manager.remove() == 0
    assert not manager.sources.exists()
    assert not manager.preferences.exists()
    assert not manager.keyring.exists()


def test_status_reports_missing_repository(tmp_path, capsys):
    manager = make_manager(tmp_path, [])

    assert manager.status() is False
    assert "no instalado" in capsys.readouterr().out
