# katoolin

Instala herramientas de Kali Linux en sistemas Debian/Ubuntu desde un único menú o desde la línea de comandos.

> **Aviso:** añadir repositorios de terceros puede desestabilizar tu sistema. Katoolin fija la prioridad del repo de Kali a `100` para no reemplazar paquetes del sistema base, pero aun así usa `katoolin repo remove` cuando termines.

## Requisitos

- Python 3.10 o superior
- Un sistema Debian/Ubuntu con `apt-get`
- `gpg` y `dpkg-deb` (para verificar la clave del repositorio)

## Instalación

```bash
git clone https://github.com/BENDER35/katoolin-2.0.git
cd katoolin-2.0
sudo python3 katoolin.py
```

## Uso

Sin argumentos se abre el menú interactivo:

```bash
sudo python3 katoolin.py
```

Comandos del menú:

| Comando | Acción |
| --- | --- |
| `1`, `show` | Ver categorías |
| `load <n|slug>` | Cargar una categoría |
| `<n>` | Instalar una herramienta de la categoría actual |
| `99`, `0`, `all` | Instalar toda la categoría |
| `search <texto>` | Buscar herramientas |
| `repo status\|add\|remove\|update` | Gestionar el repo de Kali |
| `2`, `update` | Actualizar katoolin (`git pull --ff-only`) |
| `back`, `gohome` | Volver al menú principal |
| `3`, `help` | Ayuda |
| `4`, `exit` | Salir |

También puedes usar la CLI sin interactuar:

```bash
sudo python3 katoolin.py --list
sudo python3 katoolin.py --search nmap
sudo python3 katoolin.py --install nmap
sudo python3 katoolin.py --category web_applications --yes
sudo python3 katoolin.py --all --yes
sudo python3 katoolin.py --repo status
sudo python3 katoolin.py --repo remove
```

Añade `--dry-run` a cualquier operación para ver los comandos sin ejecutarlos, y `--no-color` para entornos sin soporte de ANSI.

## Cambios en esta versión

- Migración completa a Python 3; `katoolin.py` es solo el entry point.
- Menús como máquina de estados: `back`/`gohome` ya no generan recursión.
- Todas las órdenes externas usan listas de argumentos (`subprocess.run`), sin `os.system` ni shell.
- Lista única de herramientas en `core/categories.py`; generación de menús, búsqueda e instalación desde esa fuente.
- Repositorio Kali con clave verificada, archivo `.sources` propio y prioridad baja; nunca se modifica `/etc/apt/sources.list`.
- Las herramientas que no son paquetes apt se clonan sin ejecutar código remoto, o muestran instrucciones manuales.
- CLI no interactiva, `--dry-run`, limpieza automática del repo en sesiones interactivas y manejo limpio de `Ctrl+C`.

## Desarrollo

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install pytest ruff
python3 -m pytest
ruff check core katoolin.py tests
```

## Espejos

- GitHub: https://github.com/BENDER35/katoolin-2.0
- GitLab: https://gitlab.com/essential_repos/katoolin-2.0

La sincronización GitHub → GitLab se realiza con GitHub Actions y la inversa con un push mirror nativo de GitLab.

## Proyecto original

Creado por [LionSec](https://github.com/LionSec/katoolin).

## Uso en Windows

- **WSL2 (recomendado):** `wsl --install`, después abre Ubuntu y ejecuta los scripts `.sh` como en Linux.
- **PowerShell nativo:** los scripts de espejo tienen versión `.ps1` en `scripts/`:

```powershell
$env:GITLAB_TOKEN = "tu-token-de-gitlab"
.\scripts\mirror-to-gitlab.ps1
$env:GH_TOKEN = "tu-token-de-github"
.\scripts\mirror-to-github.ps1
```

- Si el script principal solo existe en Bash, ejecútalo desde WSL o Git Bash.


## Uso en Android

- **Termux (recomendado):** instala Termux desde F-Droid y ejecuta `pkg update && pkg install git openssh`; después clona el repositorio con `git clone <url>`.
- **Scripts de espejo para Termux:** están en `scripts/` con el sufijo `.termux.sh`:

```bash
export GITLAB_TOKEN="tu-token-de-gitlab"
./scripts/mirror-to-gitlab.termux.sh
export GH_TOKEN="tu-token-de-github"
./scripts/mirror-to-github.termux.sh
```

- Los scripts `.sh` originales también funcionan en Termux. Si alguna herramienta requiere escritorio, usa `proot-distro install ubuntu`.


## Versión Windows (.NET)

El espejo también está implementado en C#/.NET 10 en `dotnet/MirrorNet`:

```powershell
cd dotnet\MirrorNet
dotnet publish -c Release -r win-x64 --self-contained false
$env:GITLAB_TOKEN = "tu-token-de-gitlab"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=gitlab
$env:GH_TOKEN = "tu-token-de-github"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=github
```

Los repositorios de destino ya vienen configurados en `mirror.json`; también puedes indicarlos con `--repo=owner/name.git`.

<!-- PLATAFORMAS:INICIO -->
## Plataformas: Windows · Android (APK) · Termux y espejo GitHub <-> GitLab

| Plataforma | Versión en este repo | Uso |
|---|---|---|
| Linux | Programa principal del repo (`katoolin.py`) | Ejecuta el programa como indica el README principal |
| Windows | `windows/katoolin-2-0.cmd` / `windows/katoolin-2-0.ps1` | `powershell -ExecutionPolicy Bypass -File windows\katoolin-2-0.ps1 --list` · `windows\katoolin-2-0.cmd` |
| Android (APK) | `android/katoolin-2-0.apk` (WebView + puente a Termux) | Instala el APK y pulsa «Ejecutar en Termux» (requiere Termux de F-Droid) |
| Termux | `termux/katoolin-2-0.sh` | `bash termux/katoolin-2-0.sh --install` · `bash termux/katoolin-2-0.sh --list` · `bash termux/katoolin-2-0.sh --run 1` |

- **Espejo bidireccional automático:** GitHub: https://github.com/BENDER35/katoolin-2.0 · GitLab: https://gitlab.com/BENDER_5000/katoolin-2.0
- GitLab → GitHub: *push mirror* nativo de GitLab (Settings → Repository → Mirroring) + respaldo `mirror-pull-gitlab.yml`.
- GitHub → GitLab: workflow `mirror-to-gitlab.yml` + `scripts/mirror.sh --to gitlab` (sin `--force`; si diverge, avisa).
- Verificar sin escribir: `bash scripts/mirror.sh --to gitlab --verify` y `bash scripts/mirror.sh --to github --verify`.
- Detalle completo y comandos de compilación: [`PLATAFORMAS.md`](PLATAFORMAS.md).
<!-- PLATAFORMAS:FIN -->
