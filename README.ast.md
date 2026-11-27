# katoolin

Instala ferramientes de Kali Linux en sistemes Debian/Ubuntu dende un únicu menú o dende la llinia de comandos.

> **Avisu:** amestar repositorios de terceros pue desestabilizar el sistema. Katoolin afita la prioridá del repo de Kali a `100` pa nun sustituir paquetes de la base, pero usa `katoolin repo remove` cuando termines.

# Requisitos

- Python 3.10 o superior
- Un sistema Debian/Ubuntu con `apt-get`
- `gpg` y `dpkg-deb` (pa verificar la clave del repositoriu)

# Instalación

```bash
git clone https://github.com/BENDER35/katoolin-2.0.git
cd katoolin-2.0
sudo python3 katoolin.py
```

# Usu

Ensin argumentos ábrese'l menú interactivu:

```bash
sudo python3 katoolin.py
```

Comandos del menú:

| Comandu | Acción |
| --- | --- |
| `1`, `show` | Ver categoríes |
| `load <n|slug>` | Cargar una categoría |
| `<n>` | Instalar una ferramiente de la categoría actual |
| `99`, `0`, `all` | Instalar tola categoría |
| `search <testu>` | Buscar ferramientes |
| `repo status|add|remove|update` | Xestionar el repo de Kali |
| `2`, `update` | Actualizar katoolin (`git pull --ff-only`) |
| `back`, `gohome` | Volver al menú principal |
| `3`, `help` | Ayuda |
| `4`, `exit` | Salir |

Tamién pue usase la CLI ensin interactuar:

```bash
sudo python3 katoolin.py --list
sudo python3 katoolin.py --search nmap
sudo python3 katoolin.py --install nmap
sudo python3 katoolin.py --category web_applications --yes
sudo python3 katoolin.py --all --yes
sudo python3 katoolin.py --repo status
sudo python3 katoolin.py --repo remove
```

Amesta `--dry-run` a cualquier operación pa ver los comandos ensin executalos, y `--no-color` pa entornos ensin ANSI.

# Cambeos nesta versión

- Migración completa a Python 3; `katoolin.py` ye solo l'entry point.
- Menús como máquina d'estaos: `back`/`gohome` ya nun xeneren recursión.
- Toes les órdenes esternes usen llistes d'argumentos (`subprocess.run`), ensin `os.system` nin shell.
- Llista única de ferramientes en `core/categories.py`; menús, busca ya instalación xenerense dende esa fonte.
- Repositoriu Kali con clave verificada, archivu `.sources` propiu y prioridá baxa; nunca se toca `/etc/apt/sources.list`.
- Les ferramientes que nun son paquetes apt clónense ensin executar códigu remotu, o amuesen instrucciones manuales.
- CLI non interactiva, `--dry-run`, llimpieza automática del repo en sesiones interactives y manexu llimpiu de `Ctrl+C`.

# Desarrollu

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install pytest ruff
python3 -m pytest
ruff check core katoolin.py tests
```

# Espeyos

- GitHub: https://github.com/BENDER35/katoolin-2.0
- GitLab: https://gitlab.com/essential_repos/katoolin-2.0

La sincronización GitHub → GitLab faise con GitHub Actions y la inversa con un push mirror nativu de GitLab.

# Proyeutu orixinal

Creadu por [LionSec](https://github.com/LionSec/katoolin).
