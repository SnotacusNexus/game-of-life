"""Built-in Game of Life patterns stored as RLE strings."""

# Each pattern: (rle_string, name)
# RLE format: #N name, #C comment, x = w, y = h, rule = B3/S23
# Then: tag$tag! where b=dead, o=alive, $=newline, !=end

PATTERNS = {}

def _parse_rle_to_array(rle):
    """Parse an RLE string into a numpy array (0=dead, 1=alive)."""
    import numpy as np
    lines = rle.strip().splitlines()
    header = None
    data_lines = []

    for line in lines:
        line = line.strip()
        if line.startswith('#'):
            continue
        if line.startswith('x'):
            header = line
        else:
            data_lines.append(line)

    # Parse header
    import re
    m = re.search(r'x\s*=\s*(\d+).*y\s*=\s*(\d+)', header)
    if not m:
        return None
    w, h = int(m.group(1)), int(m.group(2))

    data = ''.join(data_lines)
    if data.endswith('!'):
        data = data[:-1]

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
                # 'b' = dead, do nothing
                col += count
                i += 1
            else:
                break

    return grid


# ── Still Lifes ──────────────────────────────────────────────────

PATTERNS['Block'] = _parse_rle_to_array("""#N Block
x = 2, y = 2, rule = B3/S23
2o$2o!""")

PATTERNS['Beehive'] = _parse_rle_to_array("""#N Beehive
x = 4, y = 3, rule = B3/S23
2b2o$bo2bo$2b2o!""")

PATTERNS['Loaf'] = _parse_rle_to_array("""#N Loaf
x = 4, y = 4, rule = B3/S23
b2o$o2bo$bobo$2bo!""")

PATTERNS['Boat'] = _parse_rle_to_array("""#N Boat
x = 3, y = 3, rule = B3/S23
2o$obo$bo!""")

# ── Oscillators ──────────────────────────────────────────────────

PATTERNS['Blinker'] = _parse_rle_to_array("""#N Blinker
x = 3, y = 1, rule = B3/S23
3o!""")

PATTERNS['Toad'] = _parse_rle_to_array("""#N Toad
x = 4, y = 2, rule = B3/S23
b3o$3o!""")

PATTERNS['Beacon'] = _parse_rle_to_array("""#N Beacon
x = 4, y = 4, rule = B3/S23
2o$obo$2bobo$2b2o!""")

PATTERNS['Pulsar'] = _parse_rle_to_array("""#N Pulsar
x = 13, y = 13, rule = B3/S23
2b3o3b3o$2o4bob4o$2o4bob4o$2b3o3b3o2$2b3o3b3o$2o4bob4o$2o4bob4o$2b3o3b3o!""")

PATTERNS['Pentadecathlon'] = _parse_rle_to_array("""#N Pentadecathlon
x = 10, y = 3, rule = B3/S23
3o4b3o$o2b4o2bo$3o4b3o!""")

# ── Spaceships ───────────────────────────────────────────────────

PATTERNS['Glider'] = _parse_rle_to_array("""#N Glider
x = 3, y = 3, rule = B3/S23
bo$2bo$3o!""")

PATTERNS['LWSS'] = _parse_rle_to_array("""#N Lightweight Spaceship
x = 4, y = 5, rule = B3/S23
bo2b$o3b$o3b$o2b$2b2o!""")

PATTERNS['MWSS'] = _parse_rle_to_array("""#N Medium-weight Spaceship
x = 5, y = 5, rule = B3/S23
3b2o$4bo$o3bo$2obo$b2o!""")

# ── Guns ─────────────────────────────────────────────────────────

PATTERNS['Gosper Glider Gun'] = _parse_rle_to_array("""#N Gosper Glider Gun
x = 36, y = 9, rule = B3/S23
2bo$2bo$b3o4$24bo$22bobo$12b2o7b2o12b2o$11bo3bo4b2o12b2o$2o8bo5bo3b2o$2o8bo3bob2o4bobo$10bo5bo7bo$11bo3bo$12b2o!""")

# ── Methuselahs ──────────────────────────────────────────────────

PATTERNS['Diehard'] = _parse_rle_to_array("""#N Diehard
x = 8, y = 3, rule = B3/S23
2o3b3o$2obo2bo$3b2o!""")

PATTERNS['Acorn'] = _parse_rle_to_array("""#N Acorn
x = 7, y = 3, rule = B3/S23
bo5b$3bo3b$2o2b3o!""")

# ── Organize by category ────────────────────────────────────────

PATTERN_CATEGORIES = {
    'Still Lifes': ['Block', 'Beehive', 'Loaf', 'Boat'],
    'Oscillators': ['Blinker', 'Toad', 'Beacon', 'Pulsar', 'Pentadecathlon'],
    'Spaceships': ['Glider', 'LWSS', 'MWSS'],
    'Guns': ['Gosper Glider Gun'],
    'Methuselahs': ['Diehard', 'Acorn'],
}


def list_patterns():
    """Return sorted list of pattern names."""
    return sorted(PATTERNS.keys())


def get_pattern(name):
    """Return the numpy array for a named pattern, or None."""
    return PATTERNS.get(name)
