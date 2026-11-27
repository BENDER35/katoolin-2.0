"""Kali repository management without touching /etc/apt/sources.list."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import urllib.request
from collections.abc import Callable
from pathlib import Path

KEY_FINGERPRINT = "ED444FF07D8D0BF6"
KEYRING_INDEX = "https://http.kali.org/kali/pool/main/k/kali-archive-keyring/"

Runner = Callable[..., subprocess.CompletedProcess]


class RepositoryError(RuntimeError):
    pass


class RepositoryManager:
    """Add, remove and inspect the Kali apt source used by Katoolin."""

    def __init__(
        self,
        sources: Path | None = None,
        preferences: Path | None = None,
        keyring: Path | None = None,
        runner: Runner | None = None,
    ) -> None:
        self.sources = Path(sources or "/etc/apt/sources.list.d/katoolin.sources")
        self.preferences = Path(preferences or "/etc/apt/preferences.d/katoolin")
        self.keyring = Path(keyring or "/usr/share/keyrings/katoolin-archive-keyring.pgp")
        self.runner: Runner = runner or subprocess.run

    # -- public API -----------------------------------------------------
    def is_installed(self) -> bool:
        return self.sources.exists()

    def status(self) -> bool:
        installed = self.is_installed()
        print(f"* Repositorio Kali: {'instalado' if installed else 'no instalado'}")
        if installed:
            print(f"  Source:      {self.sources}")
            print(f"  Keyring:     {self.keyring} ({'ok' if self.keyring.exists() else 'falta'})")
            priority = "ok" if self.preferences.exists() else "falta"
            print(f"  Prioridad:   {self.preferences} ({priority})")
            print("  Desinstala con: katoolin repo remove")
        return installed

    def add(self) -> int:
        """Install the signed-by key, source file and low apt priority."""
        self._require_root()
        was_installed = self.is_installed()
        try:
            if not self.keyring.exists():
                self._install_key()
            self._write_atomic(self.sources, self._sources_content())
            self._write_atomic(self.preferences, self._preferences_content())
            status = self.update()
        except (OSError, RepositoryError) as exc:
            print(f"E: {exc}")
            if not was_installed:
                self._cleanup_files()
            return 1
        if status != 0 and not was_installed:
            self._cleanup_files()
        return status

    def remove(self) -> int:
        """Remove only files created by Katoolin."""
        self._require_root()
        for path in (self.sources, self.preferences, self.keyring):
            if path.exists():
                try:
                    path.unlink()
                    print(f"* Eliminado {path}")
                except OSError as exc:
                    print(f"E: No se pudo eliminar {path}: {exc}")
                    return 1
        return 0

    def update(self) -> int:
        """Refresh apt metadata using only Katoolin's source file."""
        self._require_root()
        if not self.sources.exists():
            print("E: El repositorio de Kali no está instalado")
            return 1
        command = [
            "apt-get", "update",
            "-o", f"Dir::Etc::sourcelist={self.sources}",
            "-o", "Dir::Etc::sourceparts=-",
            "-o", "APT::Get::List-Cleanup=0",
        ]
        result = self.runner(command, check=False)
        return int(result.returncode)

    # -- internals ------------------------------------------------------
    def _sources_content(self) -> str:
        return (
            "Types: deb\n"
            "URIs: https://http.kali.org/kali\n"
            "Suites: kali-rolling\n"
            "Components: main contrib non-free non-free-firmware\n"
            f"Signed-By: {self.keyring}\n"
        )

    @staticmethod
    def _preferences_content() -> str:
        return (
            "# Katoolin: instala paquetes de Kali sin sustituir el sistema base\n"
            "Package: *\n"
            "Pin: release o=Kali\n"
            "Pin-Priority: 100\n"
        )

    @staticmethod
    def _require_root() -> None:
        if hasattr(os, "geteuid") and os.geteuid() != 0:
            raise RepositoryError("Este script requiere privilegios de root (sudo)")

    @staticmethod
    def _write_atomic(path: Path, content: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(content)
            os.chmod(temporary, 0o644)
            os.replace(temporary, path)
        except BaseException:
            Path(temporary).unlink(missing_ok=True)
            raise

    def _cleanup_files(self) -> None:
        for path in (self.sources, self.preferences):
            path.unlink(missing_ok=True)

    def _install_key(self) -> None:
        """Download the official keyring .deb, extract it and verify its key."""
        url = self._latest_keyring_url()
        with tempfile.TemporaryDirectory(prefix="katoolin-key-") as directory:
            temporary = Path(directory)
            package = temporary / "kali-archive-keyring.deb"
            with urllib.request.urlopen(url, timeout=30) as response, package.open("wb") as target:
                shutil.copyfileobj(response, target)

            extracted = temporary / "extracted"
            extracted.mkdir()
            result = self.runner(
                ["dpkg-deb", "-x", str(package), str(extracted)], check=False
            )
            if result.returncode != 0:
                raise RepositoryError("No se pudo extraer kali-archive-keyring")

            candidates = list(extracted.rglob("*.pgp")) + list(extracted.rglob("*.gpg"))
            if not candidates:
                raise RepositoryError("El paquete de claves no contiene un keyring")
            if not self._verify_fingerprint(candidates[0]):
                raise RepositoryError("La clave descargada no coincide con ED444FF07D8D0BF6")

            self.keyring.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(candidates[0], self.keyring)
            os.chmod(self.keyring, 0o644)
        print(f"* Clave de Kali instalada en {self.keyring}")

    def _latest_keyring_url(self) -> str:
        try:
            with urllib.request.urlopen(KEYRING_INDEX, timeout=30) as response:
                html = response.read().decode("utf-8", errors="replace")
        except OSError as exc:
            raise RepositoryError(f"No se pudo consultar {KEYRING_INDEX}: {exc}") from exc
        names = re.findall(r'href="(kali-archive-keyring_[^"]+_all\.deb)"', html)
        if not names:
            raise RepositoryError("No se encontró kali-archive-keyring en el repositorio de Kali")
        return KEYRING_INDEX + sorted(names)[-1]

    def _verify_fingerprint(self, keyring: Path) -> bool:
        try:
            result = self.runner(
                ["gpg", "--show-keys", "--with-colons", str(keyring)],
                check=False,
                capture_output=True,
                text=True,
            )
        except FileNotFoundError as exc:
            raise RepositoryError("Se necesita gpg para verificar la clave de Kali") from exc
        return KEY_FINGERPRINT.casefold() in str(result.stdout).casefold()
