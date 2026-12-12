#!/usr/bin/env python3
"""64-Maze Blitz solver.

Reads a batch of mazes and prints, per maze, the shortest 4-directional
path length from 'S' to 'E' (or -1 when the exit cannot be reached).

Two input modes are supported:
  * batch files: every /input/<id>.in produces /output/<id>.out
  * stream mode: stdin -> stdout (used by the public sample)

Speed notes
-----------
* The whole input is tokenised once with bytes.split(), which runs in C.
* Each maze is embedded in a one-cell wall border, so the search inner
  loop never needs row/column bounds checks -- stepping off the real grid
  just lands on a '#' cell.
* The search is bidirectional BFS: one frontier grows from 'S', the other
  from 'E', always expanding whichever frontier is currently smaller, one
  whole level at a time.  On maze-like grids the two searches meet after
  exploring a small fraction of the cells a one-way BFS would visit; on
  open grids it is still at least as fast.  The first cell generated that
  the other side has already reached gives the exact shortest length
  (level-synchronous expansion makes that first contact optimal).
* Two flavours of the same search are kept because their constant factors
  differ: on dense, corridor-style mazes plain distance lists win (no
  setup cost), while on sparser grids pre-marking walls inside the
  distance lists via bytes.translate() removes a comparison from every
  neighbour check.  Wall density plus a glance at two middle rows picks
  the flavour per maze.
"""

import os
import sys

WALL = 35  # ord('#')
START = 83  # ord('S')
EXIT = 69  # ord('E')
# translate() table: '#' -> 1, everything else -> 0.
WALL_TABLE = bytes(1 if i == WALL else 0 for i in range(256))


def _search_marked(grid, stride, start, target):
    """Bidirectional BFS with walls pre-marked in the distance lists.

    Encoding per cell: 0 = unvisited, 1 = wall, d + 2 = visited at
    distance d from that side's origin.
    """
    marked = grid.translate(WALL_TABLE)
    dist_a = list(marked)
    dist_b = list(marked)
    dist_a[start] = 2
    dist_b[target] = 2
    front_a = [start]
    front_b = [target]
    level_a = 0
    level_b = 0
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            level_a += 1
            store = level_a + 2
            nxt = []
            append = nxt.append
            for cell in front_a:
                nb = cell - 1
                if dist_a[nb] == 0:
                    other = dist_b[nb]
                    if other > 1:
                        return level_a + other - 2
                    dist_a[nb] = store
                    append(nb)
                nb = cell + 1
                if dist_a[nb] == 0:
                    other = dist_b[nb]
                    if other > 1:
                        return level_a + other - 2
                    dist_a[nb] = store
                    append(nb)
                nb = cell - stride
                if dist_a[nb] == 0:
                    other = dist_b[nb]
                    if other > 1:
                        return level_a + other - 2
                    dist_a[nb] = store
                    append(nb)
                nb = cell + stride
                if dist_a[nb] == 0:
                    other = dist_b[nb]
                    if other > 1:
                        return level_a + other - 2
                    dist_a[nb] = store
                    append(nb)
            front_a = nxt
        else:
            level_b += 1
            store = level_b + 2
            nxt = []
            append = nxt.append
            for cell in front_b:
                nb = cell - 1
                if dist_b[nb] == 0:
                    other = dist_a[nb]
                    if other > 1:
                        return level_b + other - 2
                    dist_b[nb] = store
                    append(nb)
                nb = cell + 1
                if dist_b[nb] == 0:
                    other = dist_a[nb]
                    if other > 1:
                        return level_b + other - 2
                    dist_b[nb] = store
                    append(nb)
                nb = cell - stride
                if dist_b[nb] == 0:
                    other = dist_a[nb]
                    if other > 1:
                        return level_b + other - 2
                    dist_b[nb] = store
                    append(nb)
                nb = cell + stride
                if dist_b[nb] == 0:
                    other = dist_a[nb]
                    if other > 1:
                        return level_b + other - 2
                    dist_b[nb] = store
                    append(nb)
            front_b = nxt
    return -1


def _search_plain(grid, stride, start, target):
    """Bidirectional BFS with plain -1-initialised distance lists.

    No translate()/list() setup, which pays off when the frontiers stay
    tiny (dense corridor mazes) and setup would dominate the search.
    """
    size = len(grid)
    dist_a = [-1] * size
    dist_b = [-1] * size
    dist_a[start] = 0
    dist_b[target] = 0
    front_a = [start]
    front_b = [target]
    level_a = 0
    level_b = 0
    wall = WALL
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            level_a += 1
            nxt = []
            append = nxt.append
            for cell in front_a:
                nb = cell - 1
                if dist_a[nb] < 0 and grid[nb] != wall:
                    other = dist_b[nb]
                    if other >= 0:
                        return level_a + other
                    dist_a[nb] = level_a
                    append(nb)
                nb = cell + 1
                if dist_a[nb] < 0 and grid[nb] != wall:
                    other = dist_b[nb]
                    if other >= 0:
                        return level_a + other
                    dist_a[nb] = level_a
                    append(nb)
                nb = cell - stride
                if dist_a[nb] < 0 and grid[nb] != wall:
                    other = dist_b[nb]
                    if other >= 0:
                        return level_a + other
                    dist_a[nb] = level_a
                    append(nb)
                nb = cell + stride
                if dist_a[nb] < 0 and grid[nb] != wall:
                    other = dist_b[nb]
                    if other >= 0:
                        return level_a + other
                    dist_a[nb] = level_a
                    append(nb)
            front_a = nxt
        else:
            level_b += 1
            nxt = []
            append = nxt.append
            for cell in front_b:
                nb = cell - 1
                if dist_b[nb] < 0 and grid[nb] != wall:
                    other = dist_a[nb]
                    if other >= 0:
                        return level_b + other
                    dist_b[nb] = level_b
                    append(nb)
                nb = cell + 1
                if dist_b[nb] < 0 and grid[nb] != wall:
                    other = dist_a[nb]
                    if other >= 0:
                        return level_b + other
                    dist_b[nb] = level_b
                    append(nb)
                nb = cell - stride
                if dist_b[nb] < 0 and grid[nb] != wall:
                    other = dist_a[nb]
                    if other >= 0:
                        return level_b + other
                    dist_b[nb] = level_b
                    append(nb)
                nb = cell + stride
                if dist_b[nb] < 0 and grid[nb] != wall:
                    other = dist_a[nb]
                    if other >= 0:
                        return level_b + other
                    dist_b[nb] = level_b
                    append(nb)
            front_b = nxt
    return -1


def solve_maze(rows, height, width):
    """Shortest S->E step count for one maze given as a list of bytes rows."""
    stride = width + 2
    border = b'#' * stride
    # Flat padded grid: border row, then '#row#' for every maze row, border.
    grid = b''.join([border] + [b'#' + row + b'#' for row in rows] + [border])

    start = grid.find(START)
    target = grid.find(EXIT)
    if start < 0 or target < 0:
        return -1
    if start == target:
        return 0

    # Dense mazes whose middle rows are also mixed wall/open (the classic
    # generated-maze shape) keep tiny frontiers: skip the marking setup.
    # Striped layouts (alternating solid/open rows) search wide instead,
    # so they take the marked flavour like everything sparser.
    walls = grid.count(WALL)
    if walls * 20 >= len(grid) * 9 and height >= 6:
        row_a = grid[(height // 3) * stride:(height // 3 + 1) * stride]
        row_b = grid[(2 * height // 3) * stride:(2 * height // 3 + 1) * stride]
        mixed = stride // 4
        if mixed <= row_a.count(WALL) <= stride - mixed and \
                mixed <= row_b.count(WALL) <= stride - mixed:
            return _search_plain(grid, stride, start, target)
    return _search_marked(grid, stride, start, target)


def solve_batch(data):
    """Solve one whole batch (bytes) and return the output text."""
    tokens = data.split()
    if not tokens:
        return ''
    pos = 0
    count = int(tokens[pos])
    pos += 1
    answers = []
    for _ in range(count):
        if pos + 1 >= len(tokens):
            break
        height = int(tokens[pos])
        width = int(tokens[pos + 1])
        pos += 2
        rows = tokens[pos:pos + height]
        pos += height
        # Defensive: a short row would break the flat-grid stride maths.
        if len(rows) < height:
            rows = rows + [b'#' * width] * (height - len(rows))
        answers.append(str(solve_maze(rows, height, width)))
    return '\n'.join(answers) + ('\n' if answers else '')


def run_file_mode():
    """Process /input/*.in -> /output/*.out.  Returns True if it ran."""
    try:
        names = os.listdir('/input')
    except OSError:
        return False
    inputs = sorted(name for name in names if name.endswith('.in'))
    if not inputs:
        return False
    os.makedirs('/output', exist_ok=True)
    for name in inputs:
        with open(os.path.join('/input', name), 'rb') as handle:
            data = handle.read()
        result = solve_batch(data)
        out_name = name[:-3] + '.out'
        with open(os.path.join('/output', out_name), 'w') as handle:
            handle.write(result)
    return True


def main():
    if run_file_mode():
        return
    data = sys.stdin.buffer.read()
    if data.strip():
        sys.stdout.write(solve_batch(data))


if __name__ == '__main__':
    main()
