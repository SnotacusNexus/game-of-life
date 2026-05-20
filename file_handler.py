"""File I/O for Game of Life — RLE and plaintext formats."""

import numpy as np
import os
import re


def save_rle(filename, grid, name="Untitled"):
    """Export grid to RLE format file."""
    h, w = grid.shape
    lines = []
    lines.append(f"#N {name}")
    lines.append(f"#C Saved from Game of Life")
    lines.append(f"x = {w}, y = {h}, rule = B3/S23")

    rle_line = ""
    for r in range(h):
        run = 0
        prev = None
        row_parts = []
        for c in range(w):
            val = int(grid[r, c])
            if val == prev:
                run += 1
            else:
                if prev is not None:
                    if run == 1:
                        row_parts.append('o' if prev else 'b')
                    else:
                        row_parts.append(f"{run}{'o' if prev else 'b'}")
                prev = val
                run = 1
        if run > 0:
            if run == 1:
                row_parts.append('o' if prev else 'b')
            else:
                row_parts.append(f"{run}{'o' if prev else 'b'}")
        row_parts.append('$' if r < h - 1 else '!')
        rle_line += ''.join(row_parts)

    # Wrap long lines at 70 chars
    while len(rle_line) > 70:
        lines.append(rle_line[:70])
        rle_line = rle_line[70:]
    if rle_line:
        lines.append(rle_line)

    with open(filename, 'w') as f:
        f.write('\n'.join(lines) + '\n')


def load_rle(filename):
    """Load an RLE file and return a numpy grid (0=dead, 1=alive) or None."""
    try:
        with open(filename, 'r') as f:
            content = f.read()
    except (IOError, OSError) as e:
        return None, str(e)

    return _parse_rle(content, filename)


def _parse_rle(content, filename=""):
    """Parse RLE content string into a numpy grid."""
    lines = content.strip().splitlines()
    header = None
    data_lines = []
    name = os.path.splitext(os.path.basename(filename))[0]

    for line in lines:
        line = line.strip()
        if line.startswith('#N '):
            name = line[3:].strip()
        if line.startswith('#'):
            continue
        if line.startswith('x'):
            header = line
        else:
            data_lines.append(line)

    if not header:
        return None, "No header found (expected 'x = ..., y = ...')"

    m = re.search(r'x\s*=\s*(\d+).*y\s*=\s*(\d+)', header)
    if not m:
        return None, "Could not parse header dimensions"

    w, h = int(m.group(1)), int(m.group(2))
    data = ''.join(data_lines)

    if '!' in data:
        data = data[:data.index('!')]
    # Remove whitespace
    data = re.sub(r'\s', '', data)

    rows = data.split('$')
    grid = np.zeros((h, w), dtype=np.uint8)

    for r_idx, row in enumerate(rows):
        if r_idx >= h:
            break
        col = 0
        i = 0
        while i < len(row) and col < w:
            count_str = ''
            while i < len(row) and row[i].isdigit():
                count_str += row[i]
                i += 1
            count = int(count_str) if count_str else 1
            if i < len(row):
                ch = row[i]
                if ch == 'o':
                    for c in range(count):
                        if col + c < w:
                            grid[r_idx, col + c] = 1
                col += count
                i += 1
            else:
                break

    return grid, name


def save_plaintext(filename, grid):
    """Export grid as plain 0/1 text."""
    h, w = grid.shape
    lines = []
    lines.append(f"# Game of Life - {w}x{h}")
    lines.append(f"# 1 = alive, 0 = dead")
    for r in range(h):
        lines.append(''.join(str(int(grid[r, c])) for c in range(w)))
    with open(filename, 'w') as f:
        f.write('\n'.join(lines) + '\n')


def load_plaintext(filename):
    """Load a plaintext 0/1 grid file."""
    try:
        with open(filename, 'r') as f:
            lines = f.readlines()
    except (IOError, OSError) as e:
        return None, str(e)

    data = []
    for line in lines:
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        row = []
        for ch in line:
            if ch in ('0', '1'):
                row.append(int(ch))
        if row:
            data.append(row)

    if not data:
        return None, "No data found in file"

    h, w = len(data), max(len(r) for r in data)
    grid = np.zeros((h, w), dtype=np.uint8)
    for r in range(h):
        for c in range(len(data[r])):
            grid[r, c] = data[r][c]

    return grid, "plaintext"
