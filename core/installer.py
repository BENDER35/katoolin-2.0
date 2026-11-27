"""Command execution helpers. All external commands use argv lists, never a shell."""

from __future__ import annotations

import shutil
import subprocess
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Callable

from .categories import Tool

Runner = Callable[..., subprocess.CompletedProcess]


class Installer:
    """Install tools with apt or clone source tools without executing them."""

    def __init__(
        self,
        runner: Runner | None = None,
        dry_run: bool = False,
        tools_dir: Path = Path("/opt/katoolin-tools"),
    ) -> None:
        self.runner: Runner = runner or subprocess.run
        self.dry_run = dry_run
        self.tools_dir = Path(tools_dir)

    def run(self, command: Sequence[str], description: str = "") -> int:
        """Run an argv command and return its exit status."""
        label = description or " ".join(command)
        if self.dry_run:
            print(f"[dry-run] {label}")
            return 0
        try:
            result = self.runner(list(command), check=False)
        except FileNotFoundError:
            print(f"E: No se encontró el ejecutable: {command[0]}")
            return 127
        except OSError as exc:
            print(f"E: No se pudo ejecutar '{label}': {exc}")
            return 1
        return int(result.returncode)

    @staticmethod
    def unique_packages(packages: Iterable[str]) -> list[str]:
        """Deduplicate package names while preserving order."""
        seen = set()
        result = []
        for package in packages:
            if package and package not in seen:
                seen.add(package)
                result.append(package)
        return result

    def install_packages(self, packages: Sequence[str], assume_yes: bool = True) -> int:
        """Install a batch of apt packages in one transaction."""
        packages = self.unique_packages(packages)
        if not packages:
            return 0
        command = ["apt-get", "install"]
        if assume_yes:
            command.append("-y")
        command.extend(packages)
        return self.run(command, description=f"apt-get install ({len(packages)} paquetes)")

    def clone_tool(self, tool: Tool) -> int:
        """Clone a source tool. Remote code is never executed."""
        if not tool.url:
            print(f"E: '{tool.name}' no tiene URL de origen")
            return 1
        slug = tool.package or tool.name.casefold().replace(" ", "-")
        target = self.tools_dir / slug
        if target.exists():
            print(f"* '{tool.name}' ya está en {target}")
        else:
            self.tools_dir.mkdir(parents=True, exist_ok=True)
            status = self.run(
                ["git", "clone", "--depth", "1", tool.url, str(target)],
                description=f"git clone {tool.name}",
            )
            if status != 0:
                return status
        if tool.note:
            print(f"* {tool.note}")
        print(f"* Código disponible en: {target}")
        return 0

    def show_info(self, tool: Tool) -> int:
        """Explain how to obtain a tool that Katoolin cannot install automatically."""
        print(f"* {tool.name}: {tool.note or 'Consulta el sitio del proyecto.'}")
        if tool.url:
            print(f"  {tool.url}")
        return 0

    def install_tools(self, tools: Sequence[Tool], assume_yes: bool = True) -> int:
        """Install a mixed list of apt, git and informational tools."""
        packages: list[str] = []
        status = 0
        for tool in tools:
            if tool.kind == "apt":
                packages.append(tool.package)
            elif tool.kind == "git":
                status = self.clone_tool(tool) or status
            else:
                status = self.show_info(tool) or status
        return self.install_packages(packages, assume_yes=assume_yes) or status

    @staticmethod
    def self_update(repo_root: Path, runner: Runner | None = None) -> int:
        """Fast-forward the local checkout, if it is a git repository."""
        if not (repo_root / ".git").exists():
            print("E: Esta instalación no es un checkout de git; usa tu gestor de paquetes.")
            return 1
        run = runner or subprocess.run
        return int(run(["git", "-C", str(repo_root), "pull", "--ff-only"], check=False).returncode)


def command_exists(command: str) -> bool:
    return shutil.which(command) is not None
