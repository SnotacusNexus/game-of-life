"""Grid class — numpy-backed Game of Life simulation engine."""

import numpy as np
import config


class Grid:
    """Holds a 2D numpy array of cells and applies Conway's GoL rules."""

    def __init__(self, rows=None, cols=None):
        self.rows = rows or config.DEFAULT_ROWS
        self.cols = cols or config.DEFAULT_COLS
        self.grid = np.zeros((self.rows, self.cols), dtype=np.uint8)
        self.generation = 0
        self.toroidal = False

    # ── state queries ──────────────────────────────────────────────

    @property
    def population(self):
        return int(self.grid.sum())

    def is_alive(self, r, c):
        if 0 <= r < self.rows and 0 <= c < self.cols:
            return bool(self.grid[r, c])
        return False

    # ── state mutations ────────────────────────────────────────────

    def toggle(self, r, c):
        if 0 <= r < self.rows and 0 <= c < self.cols:
            self.grid[r, c] ^= 1

    def set_cell(self, r, c, val):
        if 0 <= r < self.rows and 0 <= c < self.cols:
            self.grid[r, c] = 1 if val else 0

    def clear(self):
        self.grid.fill(0)
        self.generation = 0

    def randomize(self, density=0.3):
        self.grid = (np.random.random((self.rows, self.cols)) < density).astype(np.uint8)
        self.generation = 0

    # ── GoL step ───────────────────────────────────────────────────

    def update(self):
        """Advance one generation using Conway's Game of Life rules."""
        if self.toroidal:
            # Pad with wrap-around edges
            padded = np.pad(self.grid, 1, mode='wrap')
        else:
            # Pad with zeros (dead edge)
            padded = np.pad(self.grid, 1, mode='constant', constant_values=0)

        # Count live neighbors via 3x3 convolution (sum of 8 surrounding cells)
        neighbors = (
            padded[:-2, :-2] + padded[:-2, 1:-1] + padded[:-2, 2:] +
            padded[1:-1, :-2] + padded[1:-1, 2:] +
            padded[2:, :-2] + padded[2:, 1:-1] + padded[2:, 2:]
        )

        center = self.grid

        # Rules
        birth = (neighbors == 3) & (center == 0)
        survive = ((neighbors == 2) | (neighbors == 3)) & (center == 1)

        new_grid = np.zeros_like(center)
        new_grid[birth | survive] = 1
        self.grid = new_grid
        self.generation += 1

    # ── resize ─────────────────────────────────────────────────────

    def resize(self, new_rows, new_cols):
        """Resize the grid, centering existing content."""
        new_grid = np.zeros((new_rows, new_cols), dtype=np.uint8)

        # Center the old content
        r_offset = (new_rows - self.rows) // 2
        c_offset = (new_cols - self.cols) // 2

        r_start = max(0, r_offset)
        r_end = min(new_rows, r_offset + self.rows)
        c_start = max(0, c_offset)
        c_end = min(new_cols, c_offset + self.cols)

        old_r_start = max(0, -r_offset)
        old_r_end = old_r_start + (r_end - r_start)
        old_c_start = max(0, -c_offset)
        old_c_end = old_c_start + (c_end - c_start)

        new_grid[r_start:r_end, c_start:c_end] = self.grid[old_r_start:old_r_end, old_c_start:old_c_end]

        self.grid = new_grid
        self.rows = new_rows
        self.cols = new_cols

    # ── import / export ────────────────────────────────────────────

    def load_array(self, arr):
        """Replace grid with a 2D numpy array (uint8, 0/1)."""
        self.grid = arr.astype(np.uint8)
        self.rows, self.cols = self.grid.shape
        self.generation = 0

    def get_subgrid(self, r, c, h, w):
        """Return a subgrid view for pattern placement."""
        return self.grid[max(0, r):min(self.rows, r+h), max(0, c):min(self.cols, c+w)]
