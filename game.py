"""Main Game of Life application — game loop, events, rendering."""

import sys
import os

import pygame
import numpy as np

import config
from grid import Grid
from menu import Button, Dropdown, MenuBar
from dialog import GridSizeDialog
from file_handler import save_rle, load_rle, save_plaintext, load_plaintext
from patterns import list_patterns, get_pattern


class GameOfLife:
    """Main application class — orchestrates grid, rendering, and UI."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Conway's Game of Life")
        self.screen = pygame.display.set_mode((config.WINDOW_WIDTH, config.WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self._font = pygame.font.SysFont('monospace', 13)
        self._title_font = pygame.font.SysFont('monospace', 16, bold=True)

        # Core state
        self.grid = Grid()
        self.running = False
        self.dragging = False
        self.drag_state = None  # True = painting alive, False = painting dead
        self.dialog = None
        self.pattern_mode = None  # Name of pattern being placed
        self.message = None
        self.message_timer = 0

        # Build menu
        self._build_menu()

        # Status bar area
        self.grid_area_top = config.MENU_HEIGHT
        self.grid_area_bottom = config.WINDOW_HEIGHT - config.STATUS_HEIGHT

    def _build_menu(self):
        """Create all menu buttons and dropdowns."""
        btn_w, btn_h, gap = 80, 34, 6
        x = gap

        self._play_btn = Button(
            (x, 7, btn_w, btn_h), "▶ Play", self._toggle_play,
            color=config.COLOR_BUTTON, hover_color=(0, 120, 60))
        x += btn_w + gap

        step_btn = Button(
            (x, 7, 60, btn_h), "⏭ Step", self._step)
        x += 60 + gap

        clear_btn = Button(
            (x, 7, btn_w, btn_h), "Clear", self._clear_grid)
        x += btn_w + gap

        random_btn = Button(
            (x, 7, btn_w, btn_h), "Random", self._randomize)
        x += btn_w + gap

        size_btn = Button(
            (x, 7, 80, btn_h), "Grid Size", self._grid_size_dialog)
        x += 80 + gap

        load_btn = Button(
            (x, 7, btn_w, btn_h), "Load", self._load_file)
        x += btn_w + gap

        save_btn = Button(
            (x, 7, btn_w, btn_h), "Save", self._save_file)
        x += btn_w + gap

        # Pattern dropdown
        patterns = list_patterns()
        self._pattern_dd = Dropdown(
            (x, 7, 90, btn_h), "Patterns", patterns, self._place_pattern)
        x += 90 + gap

        # Toroidal toggle
        self._toroidal_btn = Button(
            (x, 7, 70, btn_h), "☐ Wrap", self._toggle_toroidal)
        x += 70 + gap

        quit_btn = Button(
            (config.WINDOW_WIDTH - btn_w - gap, 7, btn_w, btn_h),
            "Quit", self._quit)
        # Use a slightly different color for quit
        quit_btn.color = (80, 30, 30)
        quit_btn.hover_color = (120, 40, 40)

        self.menu_bar = MenuBar(
            [self._play_btn, step_btn, clear_btn, random_btn,
             size_btn, load_btn, save_btn, self._toroidal_btn, quit_btn],
            [self._pattern_dd]
        )

    # ── Menu callbacks ─────────────────────────────────────────────

    def _toggle_play(self):
        self.running = not self.running
        self._play_btn.set_text("⏸ Pause" if self.running else "▶ Play")
        self._play_btn.color = config.COLOR_BUTTON if not self.running else (0, 80, 50)
        self._set_message("Simulation " + ("running" if self.running else "paused"))

    def _step(self):
        if not self.running:
            self.grid.update()
            self._set_message(f"Generation {self.grid.generation}")

    def _clear_grid(self):
        self.grid.clear()
        self.running = False
        self._play_btn.set_text("▶ Play")
        self._play_btn.color = config.COLOR_BUTTON
        self._set_message("Grid cleared")

    def _randomize(self):
        self.grid.randomize(0.25)
        self.running = False
        self._play_btn.set_text("▶ Play")
        self._play_btn.color = config.COLOR_BUTTON
        self._set_message("Randomized")

    def _grid_size_dialog(self):
        if not self.dialog:
            self.dialog = GridSizeDialog(self.grid.rows, self.grid.cols)

    def _toggle_toroidal(self):
        self.grid.toroidal = not self.grid.toroidal
        self._toroidal_btn.set_text("☑ Wrap" if self.grid.toroidal else "☐ Wrap")
        self._set_message("Toroidal: " + ("ON" if self.grid.toroidal else "OFF"))

    def _load_file(self):
        """Open file dialog to load RLE or plaintext grid."""
        try:
            import tkinter as tk
            from tkinter import filedialog
            root = tk.Tk()
            root.withdraw()
            path = filedialog.askopenfilename(
                title="Load Pattern",
                filetypes=[("RLE files", "*.rle"), ("Plain text", "*.txt *.cells"), ("All files", "*.*")]
            )
            root.destroy()
            if not path:
                return

            ext = os.path.splitext(path)[1].lower()
            if ext == '.rle':
                grid_data, name = load_rle(path)
            else:
                grid_data, name = load_plaintext(path)

            if grid_data is None:
                self._set_message(f"Error: {name}")
                return

            self.grid.load_array(grid_data)
            self.running = False
            self._play_btn.set_text("▶ Play")
            self._play_btn.color = config.COLOR_BUTTON
            self._set_message(f"Loaded: {os.path.basename(path)}")
        except Exception as e:
            self._set_message(f"Load error: {e}")

    def _save_file(self):
        """Open file dialog to save current grid."""
        try:
            import tkinter as tk
            from tkinter import filedialog
            root = tk.Tk()
            root.withdraw()
            path = filedialog.asksaveasfilename(
                title="Save Pattern",
                defaultextension=".rle",
                filetypes=[("RLE format", "*.rle"), ("Plain text", "*.txt"), ("All files", "*.*")]
            )
            root.destroy()
            if not path:
                return

            ext = os.path.splitext(path)[1].lower()
            if ext in ('.txt', '.cells'):
                save_plaintext(path, self.grid.grid)
            else:
                save_rle(path, self.grid.grid)
            self._set_message(f"Saved: {os.path.basename(path)}")
        except Exception as e:
            self._set_message(f"Save error: {e}")

    def _place_pattern(self, idx):
        """Enter pattern placement mode for the selected pattern."""
        patterns = list_patterns()
        if idx < 0 or idx >= len(patterns):
            return
        name = patterns[idx]
        self.pattern_mode = name
        self._pattern_dd.set_text(f"▶ {name}")
        self._set_message(f"Click grid to place: {name}  [ESC to cancel]")

    def _quit(self):
        pygame.quit()
        sys.exit(0)

    # ── Helpers ────────────────────────────────────────────────────

    def _set_message(self, msg):
        self.message = msg
        self.message_timer = 3000  # Show for 3 seconds

    def _cell_at_pos(self, pos):
        """Convert screen position to grid (row, col). Return None if outside grid area."""
        mx, my = pos
        if my < self.grid_area_top or my >= self.grid_area_bottom:
            return None
        grid_display_h = self.grid_area_bottom - self.grid_area_top
        cell_size = min(
            grid_display_h // self.grid.rows,
            config.WINDOW_WIDTH // self.grid.cols
        )
        grid_pixel_w = self.grid.cols * cell_size
        grid_pixel_h = self.grid.rows * cell_size
        offset_x = (config.WINDOW_WIDTH - grid_pixel_w) // 2
        offset_y = self.grid_area_top + (grid_display_h - grid_pixel_h) // 2

        c = (mx - offset_x) // cell_size
        r = (my - offset_y) // cell_size
        if 0 <= r < self.grid.rows and 0 <= c < self.grid.cols:
            return r, c
        return None

    # ── Event handling ─────────────────────────────────────────────

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit()

            # Dialog gets first crack at events
            if self.dialog:
                self.dialog.handle_event(event)
                if not self.dialog.active and self.dialog.result:
                    new_rows, new_cols = self.dialog.result
                    self.grid.resize(new_rows, new_cols)
                    self._set_message(f"Grid resized to {new_cols}×{new_rows}")
                elif not self.dialog.active:
                    self.dialog = None
                if not self.dialog or not self.dialog.active:
                    self.dialog = None
                continue

            # Menu events — track if menu consumed the click
            menu_consumed = self.menu_bar.handle_event(event)

            # Pattern placement mode
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.pattern_mode:
                if menu_consumed:
                    # Click was on a menu button/dropdown item, not placing a pattern
                    continue
                cell = self._cell_at_pos(event.pos)
                if cell:
                    r, c = cell
                    pattern = get_pattern(self.pattern_mode)
                    if pattern is not None:
                        ph, pw = pattern.shape
                        # Center the pattern at click point
                        r_start = r - ph // 2
                        c_start = c - pw // 2
                        for pr in range(ph):
                            for pc in range(pw):
                                if pattern[pr, pc]:
                                    self.grid.set_cell(r_start + pr, c_start + pc, 1)
                        self._set_message(f"Placed: {self.pattern_mode}")
                    # Stay in pattern placement mode — click again to keep placing
                continue

            # Mouse: toggle cells (only when paused)
            if not self.running:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    cell = self._cell_at_pos(event.pos)
                    if cell:
                        r, c = cell
                        # Check if shift is held (paint alive) or not (toggle)
                        mods = pygame.key.get_mods()
                        if mods & pygame.KMOD_SHIFT:
                            self.dragging = True
                            self.drag_state = True
                            self.grid.set_cell(r, c, 1)
                        elif mods & pygame.KMOD_CTRL:
                            self.dragging = True
                            self.drag_state = False
                            self.grid.set_cell(r, c, 0)
                        else:
                            # Single click toggle
                            self.grid.toggle(r, c)

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                    # Right click = kill cells
                    cell = self._cell_at_pos(event.pos)
                    if cell:
                        self.dragging = True
                        self.drag_state = False
                        r, c = cell
                        self.grid.set_cell(r, c, 0)

                elif event.type == pygame.MOUSEMOTION and self.dragging:
                    cell = self._cell_at_pos(event.pos)
                    if cell:
                        r, c = cell
                        self.grid.set_cell(r, c, self.drag_state)

                elif event.type == pygame.MOUSEBUTTONUP:
                    self.dragging = False
                    self.drag_state = None

            # Keyboard shortcuts
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self._toggle_play()
                elif event.key == pygame.K_s and not pygame.key.get_mods() & pygame.KMOD_CTRL:
                    self._step()
                elif event.key == pygame.K_c:
                    self._clear_grid()
                elif event.key == pygame.K_r:
                    self._randomize()
                elif event.key == pygame.K_q:
                    self._quit()
                elif event.key == pygame.K_ESCAPE:
                    if self.pattern_mode:
                        self.pattern_mode = None
                        self._pattern_dd.set_text("Patterns ▼")
                        self._set_message("Pattern placement cancelled")
                elif event.key == pygame.K_l and pygame.key.get_mods() & pygame.KMOD_CTRL:
                    self._load_file()
                elif event.key == pygame.K_s and pygame.key.get_mods() & pygame.KMOD_CTRL:
                    self._save_file()

    # ── Update ─────────────────────────────────────────────────────

    def update(self):
        if self.running:
            self.grid.update()

        # Fade message
        if self.message and self.message_timer > 0:
            self.message_timer -= self.clock.get_rawtime()

    # ── Rendering ──────────────────────────────────────────────────

    def render(self):
        self.screen.fill(config.COLOR_BG)

        # ── Draw grid ──
        grid_display_h = self.grid_area_bottom - self.grid_area_top
        cell_size = min(
            grid_display_h // self.grid.rows,
            config.WINDOW_WIDTH // self.grid.cols
        )
        cell_size = max(2, cell_size)  # Minimum 2px so you can see something

        grid_pixel_w = self.grid.cols * cell_size
        grid_pixel_h = self.grid.rows * cell_size
        offset_x = (config.WINDOW_WIDTH - grid_pixel_w) // 2
        offset_y = self.grid_area_top + (grid_display_h - grid_pixel_h) // 2

        # Draw cells
        for r in range(self.grid.rows):
            for c in range(self.grid.cols):
                if self.grid.grid[r, c]:
                    x = offset_x + c * cell_size
                    y = offset_y + r * cell_size
                    # Color with slight variation for visual pop
                    color = config.COLOR_ALIVE if self.running else config.COLOR_ALIVE_HIGHLIGHT
                    self.screen.fill(color, (x + 1, y + 1, cell_size - 1, cell_size - 1))

        # Draw grid lines (only if cell size is large enough)
        if cell_size >= 6:
            for r in range(self.grid.rows + 1):
                y = offset_y + r * cell_size
                pygame.draw.line(self.screen, config.COLOR_GRID_LINE,
                                 (offset_x, y), (offset_x + grid_pixel_w, y))
            for c in range(self.grid.cols + 1):
                x = offset_x + c * cell_size
                pygame.draw.line(self.screen, config.COLOR_GRID_LINE,
                                 (x, offset_y), (x, offset_y + grid_pixel_h))

        # Grid border
        pygame.draw.rect(self.screen, config.COLOR_MENU_BORDER,
                         (offset_x, offset_y, grid_pixel_w, grid_pixel_h), 1)

        # ── Draw menu ──
        self.menu_bar.draw(self.screen)

        # ── Pattern placement cursor hint ──
        if self.pattern_mode:
            mouse_pos = pygame.mouse.get_pos()
            cell = self._cell_at_pos(mouse_pos)
            if cell:
                r, c = cell
                pattern = get_pattern(self.pattern_mode)
                if pattern is not None:
                    ph, pw = pattern.shape
                    r_start = r - ph // 2
                    c_start = c - pw // 2
                    preview_x = offset_x + c_start * cell_size
                    preview_y = offset_y + r_start * cell_size
                    preview_w = pw * cell_size
                    preview_h = ph * cell_size
                    # Semi-transparent overlay
                    overlay = pygame.Surface((preview_w, preview_h))
                    overlay.set_alpha(80)
                    overlay.fill(config.COLOR_ALIVE)
                    self.screen.blit(overlay, (preview_x, preview_y))
                    pygame.draw.rect(self.screen, (255, 255, 255),
                                     (preview_x, preview_y, preview_w, preview_h), 2)

            hint = self._font.render(f"Place: {self.pattern_mode}  [ESC to cancel]",
                                     True, config.COLOR_ALIVE)
            self.screen.blit(hint, (10, config.WINDOW_HEIGHT - 50))

        # ── Draw status bar ──
        status_rect = pygame.Rect(0, config.WINDOW_HEIGHT - config.STATUS_HEIGHT,
                                  config.WINDOW_WIDTH, config.STATUS_HEIGHT)
        pygame.draw.rect(self.screen, config.COLOR_STATUS_BG, status_rect)
        pygame.draw.line(self.screen, config.COLOR_MENU_BORDER,
                         (0, config.WINDOW_HEIGHT - config.STATUS_HEIGHT),
                         (config.WINDOW_WIDTH, config.WINDOW_HEIGHT - config.STATUS_HEIGHT), 1)

        status_texts = [
            f"Gen: {self.grid.generation}",
            f"Pop: {self.grid.population}",
            f"Grid: {self.grid.cols}×{self.grid.rows}",
            ("▶ Running" if self.running else "⏸ Paused"),
            f"FPS: {int(self.clock.get_fps())}",
        ]
        x = 10
        for text in status_texts:
            surf = self._font.render(text, True, config.COLOR_STATUS_TEXT)
            self.screen.blit(surf, (x, config.WINDOW_HEIGHT - config.STATUS_HEIGHT + 6))
            x += surf.get_width() + 16

        # ── Message toast ──
        if self.message and self.message_timer > 0:
            msg_surf = self._font.render(self.message, True, config.COLOR_ALIVE)
            msg_rect = msg_surf.get_rect(
                center=(config.WINDOW_WIDTH // 2, config.WINDOW_HEIGHT - config.STATUS_HEIGHT + 14))
            self.screen.blit(msg_surf, msg_rect)

        # ── Draw dialog overlay ──
        if self.dialog:
            self.dialog.draw(self.screen)

        pygame.display.flip()

    # ── Main loop ──────────────────────────────────────────────────

    def run(self):
        """Main game loop."""
        while True:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(config.MAX_FPS)
