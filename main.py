import os

# Cell grid marks: 0 open, 1 wall/separator, 2 visited from S, 3 from E.
CELL_TABLE = bytes(1 if i in (35, 10) else 0 for i in range(256))
# Bitset grid digits: '0' wall/separator, '1' open.
BIT_TABLE = bytes(48 if i in (35, 10) else 49 for i in range(256))


def solve_bitset(chunk, width, s, e, budget):
    """Bidirectional BFS with whole-grid Python integers as bit sets.

    One bit per cell of the row-padded grid (the separator column is a
    wall bit, so horizontal shifts never wrap).  Returns the distance,
    -1, or None when the level budget runs out (caller falls back to
    the cell search, which is better for long corridors).
    """
    body = chunk if chunk.endswith(b"\n") else chunk + b"\n"
    n = len(body)
    open_mask = int(body.translate(BIT_TABLE), 2)
    sbit = 1 << (n - 1 - s)
    ebit = 1 << (n - 1 - e)
    avail_a = open_mask ^ sbit
    avail_b = open_mask ^ ebit
    front_a = sbit
    front_b = ebit
    size_a = 1
    size_b = 1
    dist_a = 0
    dist_b = 0
    w = width
    expansions = 0
    while front_a and front_b:
        if expansions >= budget:
            return None
        expansions += 1
        if size_a <= size_b:
            new = ((front_a << 1) | (front_a >> 1)
                   | (front_a << w) | (front_a >> w)) & avail_a
            dist_a += 1
            # A new cell missing from avail_b is visited from E; by the
            # level order it sits exactly on E's current frontier level.
            if new & avail_b != new:
                return dist_a + dist_b
            avail_a ^= new
            front_a = new
            size_a = new.bit_count()
        else:
            new = ((front_b << 1) | (front_b >> 1)
                   | (front_b << w) | (front_b >> w)) & avail_b
            dist_b += 1
            if new & avail_a != new:
                return dist_a + dist_b
            avail_b ^= new
            front_b = new
            size_b = new.bit_count()
    return -1


def wall_heavy_lines(chunk, width, cols):
    """True when many rows or columns are at least 80% wall, the sign
    of serpentine corridors or walled rooms."""
    lines = chunk.split(b"\n")
    if lines and not lines[-1]:
        lines.pop()
    heavy = sum(1 for line in lines if line.count(35) * 5 >= len(line) * 4)
    if heavy * 20 > len(lines) * 3:
        return True
    rows = len(lines)
    heavy = 0
    for c in range(cols):
        if chunk[c::width].count(35) * 5 >= rows * 4:
            heavy += 1
    return heavy * 20 > cols * 3


def solve_maze(chunk):
    nl = chunk.find(10)
    cols = nl if nl >= 0 else len(chunk)
    width = cols + 1
    s = chunk.find(83)
    e = chunk.find(69)
    sr, sc = divmod(s, width)
    er, ec = divmod(e, width)
    manhattan = abs(sr - er) + abs(sc - ec)
    if manhattan == 1:
        return 1
    walls = chunk.count(35)
    if walls == 0:
        return manhattan
    # Bitset search wins on large, fairly open mazes whose shortest
    # path is not much longer than the Manhattan distance.  The gates
    # keep it away from corridor mazes (many wall-heavy rows or
    # columns, where the path winds far beyond the Manhattan distance)
    # and the level budget bounds the waste before falling back.
    if 20000 <= len(chunk) <= 240000 and 80 <= manhattan <= 950 \
            and 0.04 <= walls / len(chunk) <= 0.34 \
            and not wall_heavy_lines(chunk, width, cols):
        answer = solve_bitset(chunk, width, s, e,
                              manhattan + manhattan // 4 + 32)
        if answer is not None:
            return answer

    # Padded byte grid: the newline at the end of each row becomes a
    # wall, so left/right moves can never wrap, and the padding rows
    # stop moves off the top and bottom.
    grid = bytearray(b"\x01" * width)
    grid += chunk.translate(CELL_TABLE)
    grid += b"\x01" * width
    s += width
    e += width
    grid[s] = 2
    grid[e] = 3

    front_a = [s]
    front_b = [e]
    dist_a = 0
    dist_b = 0
    g = grid
    w = width
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            frontier = front_a
            dist_a += 1
            own = 2
            other = 3
            meet = dist_a + dist_b
            from_a = True
        else:
            frontier = front_b
            dist_b += 1
            own = 3
            other = 2
            meet = dist_a + dist_b
            from_a = False
        nxt = []
        append = nxt.append
        for p in frontier:
            n = p + 1
            v = g[n]
            if not v:
                g[n] = own
                append(n)
            elif v == other:
                return meet
            n = p - 1
            v = g[n]
            if not v:
                g[n] = own
                append(n)
            elif v == other:
                return meet
            n = p + w
            v = g[n]
            if not v:
                g[n] = own
                append(n)
            elif v == other:
                return meet
            n = p - w
            v = g[n]
            if not v:
                g[n] = own
                append(n)
            elif v == other:
                return meet
        if from_a:
            front_a = nxt
        else:
            front_b = nxt
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answers = [str(solve_maze(chunk)) for chunk in data.split(b"\n\n")]
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
