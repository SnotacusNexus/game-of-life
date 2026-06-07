# Conway's Game of Life

A cellular automaton simulation built with Python, NumPy, and Pygame.

![screenshot](https://img.shields.io/badge/python-3.10%2B-blue) ![license](https://img.shields.io/badge/license-MIT-green)

---

## Quick Start

### Play immediately (no install)

```bash
git clone https://github.com/SnotacusNexus/game-of-life.git
cd game-of-life
pip install numpy pygame
python main.py
```

### Install as a command

```bash
pip install git+https://github.com/SnotacusNexus/game-of-life.git
game-of-life
```

### System install + launcher shortcut

```bash
git clone https://github.com/SnotacusNexus/game-of-life.git
cd game-of-life
make install
```

Now search your launcher (GNOME, KDE, Ulauncher, Rofi, etc.) for **Game of Life**.

---

## Features

| Feature | Detail |
|---------|--------|
| **Simulation** | Full Conway's GoL rules (B3/S23) |
| **Toroidal wrap** | Toggle with the ☐ Wrap button |
| **Mouse editing** | Click to toggle, Shift+drag to paint alive, Ctrl+drag / Right-drag to kill |
| **Play/Pause** | Spacebar or ▶ button |
| **Step** | S key or ⏭ button — advance one generation |
| **Random fill** | R key or Random button |
| **Grid resize** | Grid Size button → presets (32²→200×150) or custom input |
| **15 built-in patterns** | Block, Blinker, Glider, Gosper Glider Gun, Pulsar, and more |
| **Pattern placement** | Select a pattern from the dropdown, click to place it centered on cursor. Dropdown stays open for rapid multi-pattern placement. ESC to cancel. |
| **File I/O** | Load/save grids in RLE (standard format) or plaintext via native file dialogs |
| **Status bar** | Generation counter, population count, grid size, FPS |

### Controls

| Input | Action |
|-------|--------|
| Left click (paused) | Toggle cell |
| Shift + drag (paused) | Paint cells alive |
| Ctrl + drag / Right-drag (paused) | Paint cells dead |
| **Space** | Play / Pause |
| **S** | Step one generation |
| **C** | Clear grid |
| **R** | Random fill |
| **Ctrl+L** | Load file |
| **Ctrl+S** | Save file |
| **Q** | Quit |
| **ESC** | Cancel pattern placement |

---

## Packaging & Distribution

The project ships with multiple ways to package and distribute. All of these work on **any Linux distribution**.

### `make install` — System-wide install

Installs the game as a pip package, copies the `.desktop` entry and icon to XDG standard directories.

```bash
make install
# → pip installs 'game-of-life' command
# → ~/.local/share/applications/game-of-life.desktop
# → ~/.local/share/icons/.../game-of-life.png
```

After `make install`, the game shows up in your application launcher. Run it with `game-of-life` from a terminal or click the icon.

### `make install` is **idempotent** — run it again and nothing breaks.

### `make portable` — Self-contained tarball (~37MB)

Bundles the source code, assets, and a complete Python virtual environment with all dependencies into a single compressed tarball. **No Python or pygame required on the target machine.**

```bash
make portable
# → dist/game-of-life-portable.tar.gz (~37MB)
```

Ship it to any Linux box:

```bash
scp dist/game-of-life-portable.tar.gz user@other-box:~/
ssh user@other-box
tar xzf game-of-life-portable.tar.gz
cd game-of-life-portable
./run.sh
```

The `run.sh` launcher auto-detects the bundled venv and launches the game — no setup needed.

### `pip install` — Standard Python distribution

```bash
pip install git+https://github.com/SnotacusNexus/game-of-life.git
game-of-life
```

Or from a local clone:

```bash
cd game-of-life
pip install .
game-of-life
```

Requires Python 3.10+ on the target machine. Pip pulls in NumPy and Pygame automatically.

### `make appimage` — Single-file executable (~60MB)

Builds a standalone ELF executable using PyInstaller inside Docker. **Zero dependencies required on the target machine** — no Python, no pygame, no nothing.

```bash
make appimage
# Then run the Docker command it prints, or:
./build-appimage.sh
# → dist/game-of-life  (standalone binary)
```

Copy the resulting binary to any Linux machine (x86_64) and run it.

```bash
scp dist/game-of-life user@other-box:~
ssh user@other-box
./game-of-life
```

The `build-appimage.sh` script also wraps the binary in AppImage format if `appimagetool` is installed on the build machine.

### `make uninstall` — Clean removal

```bash
make uninstall
```

Removes the pip package, the `.desktop` entry, and the icon.

### `make clean` — Remove build artifacts

```bash
make clean
```

---

## Project Structure

```
game-of-life/
├── main.py              # Entry point — python main.py
├── game.py              # Game loop, event handling, rendering
├── grid.py              # Numpy-backed GoL engine (+ toroidal option)
├── patterns.py          # 15 built-in patterns (Block → Gosper Gun)
├── file_handler.py      # RLE + plaintext load/save
├── menu.py              # Button, Dropdown, MenuBar UI components
├── dialog.py            # Grid Size dialog overlay
├── config.py            # Colors, sizes, constants
├── run.sh               # Smart launcher (auto-detects env)
├── game-of-life.desktop # Freedesktop entry for application launchers
├── icon.png             # 128×128 glider icon
├── pyproject.toml       # Pip-installable package definition
├── Makefile             # install/uninstall/run/portable/appimage targets
├── build-appimage.sh    # Docker-based PyInstaller + AppImage builder
└── requirements.txt     # numpy, pygame
```

---

## License

MIT — do what you want.
