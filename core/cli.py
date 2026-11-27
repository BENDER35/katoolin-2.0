"""Command line interface for Katoolin.

The interactive menu is a small state machine: there are no recursive menu
calls, so ``back``/``gohome`` cannot grow the stack or get stuck in an old loop.
"""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from . import __version__
from .categories import (
    CATEGORIES,
    CATEGORY_ORDER,
    Tool,
    all_tools,
    find_tools,
    get_category,
    title,
)
from .installer import Installer
from .repository import RepositoryError, RepositoryManager

REPO_ROOT = Path(__file__).resolve().parent.parent


class ExitSession(Exception):
    """Raised when the user asks to leave Katoolin."""


class Palette:
    RESET = "\033[0m"
    RED = "\033[1;31m"
    GREEN = "\033[1;32m"
    YELLOW = "\033[1;33m"
    CYAN = "\033[1;36m"

    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled and os.environ.get("NO_COLOR") is None

    def wrap(self, text: str, code: str) -> str:
        return f"{code}{text}{self.RESET}" if self.enabled else text

    def red(self, text: str) -> str:
        return self.wrap(text, self.RED)

    def green(self, text: str) -> str:
        return self.wrap(text, self.GREEN)

    def yellow(self, text: str) -> str:
        return self.wrap(text, self.YELLOW)

    def cyan(self, text: str) -> str:
        return self.wrap(text, self.CYAN)


@dataclass
class Session:
    palette: Palette
    installer: Installer
    repository: RepositoryManager
    assume_yes: bool = False
    repo_added: bool = False
    interactive: bool = False
    last_status: int = 0


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="katoolin",
        description="Instala herramientas de Kali Linux en sistemas Debian/Ubuntu.",
    )
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--list", action="store_true", help="listar categorías y salir")
    action.add_argument("--search", metavar="QUERY", help="buscar una herramienta")
    action.add_argument("--install", metavar="TOOL", help="instalar una herramienta")
    action.add_argument("--category", metavar="SLUG", help="instalar una categoría")
    action.add_argument("--all", action="store_true", help="instalar todas las herramientas")
    action.add_argument(
        "--repo",
        choices=("status", "add", "remove", "update"),
        help="gestionar el repositorio de Kali",
    )
    parser.add_argument(
        "command",
        nargs="*",
        help="comando interactivo opcional, p. ej. 'show', 'load=1', 'search=nmap'",
    )
    parser.add_argument("--dry-run", action="store_true", help="mostrar sin ejecutar")
    parser.add_argument("-y", "--yes", action="store_true", help="no pedir confirmación")
    parser.add_argument("--no-color", action="store_true", help="desactivar colores")
    parser.add_argument("--version", action="version", version=f"katoolin {__version__}")
    return parser.parse_args(argv)


# -- output helpers -----------------------------------------------------
def banner(palette: Palette) -> None:
    art = r"""
 $$\   $$\             $$\                         $$\ $$\
 $$ | $$  |            $$ |                        $$ |\__|
 $$ |$$  /  $$$$$$\  $$$$$$\    $$$$$$\   $$$$$$\  $$ |$$\ $$$$$$$\
 $$$$$  /   \____$$\ \_$$  _|  $$  __$$\ $$  __$$\ $$ |$$ |$$  __$$
 $$  $$<    $$$$$$$ |  {label} |$$ |$$ |$$ |  $$ |
 $$ |\$$\  $$  __$$ |  $$ |$$\ $$ |  $$ |$$ |  $$ |$$ |$$ |$$ |  $$ |
 $$ | \$$\ \$$$$$$$ |  \$$$$  |\$$$$$$  |\$$$$$$  |$$ |$$ |$$ |  $$ |
 \__|  \__| \_______|   \____/  \______/  \______/ \__|\__|\__|  \__|
"""
    print(art.format(label=palette.cyan("Kali linux tools installer")))
    print(palette.green(f"  katoolin {__version__} | {len(list(all_tools()))} herramientas"))
    print(
        palette.yellow(
            "  Aviso: añadir el repo de Kali puede desestabilizar tu sistema. "
            "Usa 'repo remove' al terminar."
        )
    )
    print()


def print_numbered(palette: Palette, items: Sequence[str], columns: int = 2) -> None:
    labels = [f"{index:>2}) {item}" for index, item in enumerate(items, 1)]
    width = min(max((len(label) for label in labels), default=0) + 2, 44)
    for offset in range(0, len(labels), columns):
        row = labels[offset : offset + columns]
        print("  " + "".join(label.ljust(width) for label in row).rstrip())


def show_categories(session: Session) -> None:
    print(session.palette.cyan("\n:: Categorías\n"))
    print_numbered(session.palette, [title(name) for name in CATEGORY_ORDER])


def show_tools(session: Session, category: str) -> None:
    tools = CATEGORIES[category]
    print(session.palette.cyan(f"\n:: {title(category)}\n"))
    print_numbered(session.palette, [tool.name for tool in tools])
    print(session.palette.yellow("\n  99) Instalar todo   0) Instalar todo   back) Volver"))


def show_help(session: Session, category: str | None = None) -> None:
    print(session.palette.cyan("\n:: Ayuda\n"))
    if category is None:
        lines = [
            "1, show              Ver categorías",
            "load <n|slug>        Cargar una categoría",
            "search <texto>       Buscar herramientas",
            "2, update            Actualizar katoolin (git pull)",
            "repo status|add|remove|update   Gestionar el repositorio",
            "3, help              Esta ayuda",
            "4, exit              Salir",
            "clear                Limpiar pantalla",
        ]
    else:
        lines = [
            "<n>                  Instalar la herramienta número n",
            "99, 0, all           Instalar toda la categoría",
            "show                 Volver a mostrar las herramientas",
            "search <texto>       Buscar herramientas",
            "back, gohome         Volver al menú principal",
            "help, clear          Ayuda / limpiar pantalla",
        ]
    for line in lines:
        print(f"  {line}")


def search(session: Session, query: str) -> None:
    matches = find_tools(query)
    if not matches:
        print(session.palette.red(f"E: No se encontró '{query}'"))
        session.last_status = 1
        return
    print(session.palette.cyan(f"\n:: Resultados para '{query}'\n"))
    for category, tool in matches:
        detail = tool.package or tool.url or tool.note
        print(f"  [{session.palette.green('+')}] {title(category):<26} {tool.name} ({detail})")


def prompt(session: Session, text: str) -> str:
    try:
        return input(text)
    except (EOFError, KeyboardInterrupt):
        print()
        raise ExitSession from None


def confirm(session: Session, message: str) -> bool:
    if session.assume_yes or session.installer.dry_run:
        return True
    answer = prompt(session, session.palette.yellow(f"{message} [y/N] ")).strip().casefold()
    return answer in {"y", "yes", "s", "si"}


# -- installation helpers ----------------------------------------------
def prepare_repository(session: Session, needed: bool) -> None:
    if not needed:
        return
    if session.installer.dry_run:
        print("[dry-run] añadir repositorio de Kali si falta")
        return
    if not session.repository.is_installed():
        status = session.repository.add()
        if status != 0:
            session.last_status = status
            raise RepositoryError("No se pudo añadir el repositorio de Kali")
        session.repo_added = True


def install_tools(session: Session, tools: Sequence[Tool], label: str) -> None:
    tools = list(tools)
    if not tools:
        return
    packages = {tool.package for tool in tools if tool.kind == "apt" and tool.package}
    print(session.palette.cyan(f"\n:: {label} ({len(tools)} herramientas)\n"))
    if len(tools) > 5 and not confirm(session, "¿Instalar todas?"):
        print("* Operación cancelada")
        return
    prepare_repository(session, needed=bool(packages))
    status = session.installer.install_tools(tools, assume_yes=session.assume_yes)
    session.last_status = status
    if status == 0:
        print(session.palette.green("\n[+] Operación completada"))
        if session.repository.is_installed():
            print(session.palette.yellow("    Recuerda: katoolin repo remove"))


def install_one(session: Session, query: str) -> None:
    matches = find_tools(query)
    exact = [
        match for match in matches
        if match[1].identifier == query.casefold() or match[1].name.casefold() == query.casefold()
    ]
    candidates = exact or matches
    # The same package can appear in several categories; that is not ambiguous.
    unique = {}
    for _, tool in candidates:
        unique.setdefault(tool.identifier, tool)
    if len(unique) == 1:
        tool = next(iter(unique.values()))
        install_tools(session, [tool], tool.name)
        return
    if not candidates:
        print(session.palette.red(f"E: No se encontró '{query}'"))
        session.last_status = 1
        return
    print(session.palette.red(f"E: '{query}' es ambiguo. Opciones:"))
    for tool in unique.values():
        print(f"  - {tool.name} ({tool.package or tool.url or tool.note})")
    session.last_status = 1


def install_category(session: Session, category: str) -> None:
    install_tools(session, CATEGORIES[category], title(category))


def install_all(session: Session) -> None:
    install_tools(session, [tool for _, tool in all_tools()], "Todas las herramientas")


def repo_action(session: Session, action: str) -> None:
    if action == "status":
        session.repository.status()
        return
    if session.installer.dry_run:
        print(f"[dry-run] repo {action}")
        return
    if action == "add":
        # Explicit adds are persistent; only auto-added repos are cleaned up.
        session.last_status = session.repository.add()
    elif action == "remove":
        session.last_status = session.repository.remove()
        session.repo_added = False
    elif action == "update":
        session.last_status = session.repository.update()
    else:
        print(session.palette.red(f"E: Acción de repositorio desconocida: {action}"))
        session.last_status = 1


def self_update(session: Session) -> None:
    if session.installer.dry_run:
        print("[dry-run] git pull --ff-only")
        return
    print("* Actualizando katoolin...")
    status = Installer.self_update(REPO_ROOT)
    session.last_status = status
    if status == 0:
        print(session.palette.yellow("W: Reinicia katoolin para usar la nueva versión"))


# -- command dispatch ---------------------------------------------------
def process_command(session: Session, line: str, current: str | None) -> str | None:
    """Handle one command. Returns the active category (None means main menu)."""
    text = line.strip().replace("=", " ", 1)
    parts = text.split()
    if not parts:
        return current
    command = parts[0].casefold()
    argument = " ".join(parts[1:])

    if command in {"exit", "quit", "q", "4"} and current is None:
        raise ExitSession

    if command in {"back", "gohome", "b"}:
        return None

    if command in {"help", "h", "3"}:
        show_help(session, current)
        return current

    if command == "clear":
        print("\033[H\033[2J", end="")
        banner(session.palette)
        return current

    if command in {"show", "1"} and current is None:
        show_categories(session)
        return current

    if command in {"show", "s"} and current is not None:
        show_tools(session, current)
        return current

    if command in {"update", "2"} and current is None:
        self_update(session)
        return current

    if command == "search":
        if not argument:
            print(session.palette.red("E: Uso: search <texto>"))
            session.last_status = 1
        else:
            search(session, argument)
        return current

    if command == "repo":
        if not argument:
            print(session.palette.red("E: Uso: repo status|add|remove|update"))
            session.last_status = 1
        else:
            repo_action(session, argument.split()[0].casefold())
        return current

    if command == "load" and current is None:
        if not argument:
            print(session.palette.red("E: Uso: load <n|slug>"))
            session.last_status = 1
            return current
        category = get_category(argument)
        if category is None:
            print(session.palette.red(f"E: Categoría inválida: {argument}"))
            session.last_status = 1
            return current
        show_tools(session, category)
        return category

    if current is None:
        category = get_category(command)
        if category is not None:
            show_tools(session, category)
            return category
        print(session.palette.red("E: Comando no válido. Escribe 'help'."))
        session.last_status = 1
        return current

    if command in {"99", "0", "all"}:
        install_category(session, current)
        return current

    if command.isdigit():
        index = int(command) - 1
        tools = CATEGORIES[current]
        if 0 <= index < len(tools):
            install_tools(session, [tools[index]], tools[index].name)
        else:
            print(session.palette.red(f"E: Número fuera de rango (1-{len(tools)})"))
            session.last_status = 1
        return current

    print(session.palette.red("E: Comando no válido. Escribe 'help'."))
    session.last_status = 1
    return current


def interactive(session: Session) -> None:
    session.interactive = True
    category: str | None = None
    banner(session.palette)
    print(session.palette.yellow("  Escribe 'help' para ver los comandos disponibles.\n"))
    while True:
        if category is None:
            prompt_text = session.palette.cyan("kat > ")
        else:
            prompt_text = session.palette.cyan(f"kat ({category}) > ")
        try:
            line = prompt(session, prompt_text)
            category = process_command(session, line, category)
        except ExitSession:
            break


def cleanup(session: Session) -> None:
    if not session.interactive or not session.repo_added or session.installer.dry_run:
        return
    print(session.palette.yellow("\n* Eliminando el repositorio añadido en esta sesión..."))
    status = session.repository.remove()
    if status == 0:
        session.repo_added = False
    elif session.last_status == 0:
        session.last_status = status


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    palette = Palette(enabled=not args.no_color)
    session = Session(
        palette=palette,
        installer=Installer(dry_run=args.dry_run),
        repository=RepositoryManager(),
        assume_yes=args.yes,
    )

    try:
        if args.list:
            show_categories(session)
        elif args.search is not None:
            search(session, args.search)
        elif args.install:
            install_one(session, args.install)
        elif args.category:
            category = get_category(args.category)
            if category is None:
                print(palette.red(f"E: Categoría inválida: {args.category}"))
                return 1
            install_category(session, category)
        elif args.all:
            install_all(session)
        elif args.repo:
            repo_action(session, args.repo)
        elif args.command:
            current: str | None = None
            for command in args.command:
                current = process_command(session, command, current)
        else:
            interactive(session)
    except ExitSession:
        return session.last_status
    except (KeyboardInterrupt, EOFError):
        print("\n* Cancelado")
        session.last_status = 130
    except RepositoryError as exc:
        print(palette.red(f"E: {exc}"))
        session.last_status = 1
    finally:
        cleanup(session)

    return session.last_status


if __name__ == "__main__":
    sys.exit(main())
