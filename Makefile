PACKAGE    := game-of-life
PROJECT    := $(shell pwd)
PYTHON     ?= python3
DESKTOP    := $(HOME)/.local/share/applications/$(PACKAGE).desktop
ICON_DST   := $(HOME)/.local/share/icons/hicolor/128x128/apps/$(PACKAGE).png
APPIMAGE   := $(PROJECT)/$(PACKAGE)-x86_64.AppImage

.PHONY: install uninstall run portable appimage clean

# ── Install to system (pip + .desktop) ────────────────────────────
install:
	@echo "==> Installing $(PACKAGE) via pip..."
	$(PYTHON) -m pip install --user -e "$(PROJECT)"
	@echo "==> Installing .desktop entry and icon..."
	mkdir -p "$(HOME)/.local/share/applications"
	mkdir -p "$(dir $(ICON_DST))"
	cp "$(PROJECT)/$(PACKAGE).desktop" "$(DESKTOP)"
	cp "$(PROJECT)/icon.png" "$(ICON_DST)"
	sed -i 's|Icon=.*|Icon=$(ICON_DST)|' "$(DESKTOP)"
	sed -i 's|Exec=.*|Exec=$(HOME)/.local/bin/$(PACKAGE)|' "$(DESKTOP)"
	@echo "==> Done.  Run 'game-of-life' or search your launcher."

# ── Uninstall ─────────────────────────────────────────────────────
uninstall:
	@echo "==> Uninstalling $(PACKAGE)..."
	-$(PYTHON) -m pip uninstall --yes $(PACKAGE) 2>/dev/null
	rm -f "$(DESKTOP)" "$(ICON_DST)"
	@echo "==> Done."

# ── Run directly ──────────────────────────────────────────────────
run:
	$(PYTHON) main.py

# ── Portable self-contained tarball ───────────────────────────────
# Creates a directory with its own venv and a run.sh launcher.
# Ship the tarball to any Linux box: tar xzf, ./run.sh
portable: $(PROJECT)/run.sh
	@echo "==> Building portable bundle..."
	rm -rf "$(PROJECT)/dist/$(PACKAGE)-portable"
	mkdir -p "$(PROJECT)/dist/$(PACKAGE)-portable"

	# Copy source and assets
	cp "$(PROJECT)/main.py" \
	   "$(PROJECT)/game.py" \
	   "$(PROJECT)/grid.py" \
	   "$(PROJECT)/patterns.py" \
	   "$(PROJECT)/file_handler.py" \
	   "$(PROJECT)/menu.py" \
	   "$(PROJECT)/dialog.py" \
	   "$(PROJECT)/config.py" \
	   "$(PROJECT)/icon.png" \
	   "$(PROJECT)/run.sh" \
	   "$(PROJECT)/requirements.txt" \
	   "$(PROJECT)/$(PACKAGE).desktop" \
	   "$(PROJECT)/dist/$(PACKAGE)-portable/"

	# Create a venv and install deps
	$(PYTHON) -m venv "$(PROJECT)/dist/$(PACKAGE)-portable/venv"
	"$(PROJECT)/dist/$(PACKAGE)-portable/venv/bin/pip" install --quiet -r "$(PROJECT)/requirements.txt"

	# Fix run.sh permissions
	chmod +x "$(PROJECT)/dist/$(PACKAGE)-portable/run.sh"

	# Create tarball
	cd "$(PROJECT)/dist" && tar czf "$(PACKAGE)-portable.tar.gz" "$(PACKAGE)-portable/"
	rm -rf "$(PROJECT)/dist/$(PACKAGE)-portable"
	@echo "==> Portable bundle: dist/$(PACKAGE)-portable.tar.gz"
	@echo "    On target: tar xzf $(PACKAGE)-portable.tar.gz && cd $(PACKAGE)-portable && ./run.sh"

# ── AppImage (requires docker or appimagetool) ────────────────────
# Builds a single-file executable that runs on ANY Linux distro.
# Uses python:3.12-slim + PyInstaller inside Docker so no host deps needed.
#
# Prerequisites: docker
appimage:
	@echo "==> Building AppImage via Docker + PyInstaller..."
	@echo "    This creates a single ~60MB executable — zero dependencies."
	@echo ""
	@echo "    docker run --rm -v $(PROJECT):/src -w /src python:3.12-slim bash -c '"
	@echo "      pip install pyinstaller numpy pygame &&"
	@echo "      pyinstaller --onefile --name $(PACKAGE) main.py &&"
	@echo "      cp dist/$(PACKAGE)/$(PACKAGE) /src/ &&"
	@echo "      echo \"Done: $(PACKAGE) — run it anywhere\""
	@echo "    '"
	@echo ""
	@echo "    Or install appimagetool and run: ./build-appimage.sh"
	@echo "    (A build script is at $(PROJECT)/build-appimage.sh)"

# ── Dev helpers ───────────────────────────────────────────────────
clean:
	rm -rf "$(PROJECT)/dist" "$(PROJECT)/build" "$(PROJECT)/*.spec" "$(PROJECT)/__pycache__" "$(PROJECT)/venv"

.PHONY: install uninstall run portable appimage clean
