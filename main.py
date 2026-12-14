import os

# '#' and '\n' -> '0', everything else -> '1' (for int(..., 2) bitmask)
BITS = bytes(48 if i in (35, 10) else 49 for i in range(256))
# '#' and '\n' -> 1 (wall/seen), everything else -> 0
WALL = bytes(1 if i in (35, 10) else 0 for i in range(256))


def cell_bfs(seg, width, start, goal):
    """Level-synchronous BFS over cells; newline guards stop row wrap."""
    pad = b"\x01" * width
    seen = bytearray(pad + seg.translate(WALL) + pad)
    start += width
    goal += width
    seen[start] = 1
    queue = [start]
    append = queue.append
    head = 0
    level_end = 1
    dist = 0
    while head < len(queue):
        dist += 1
        while head < level_end:
            u = queue[head]
            head += 1
            v = u - 1
            if not seen[v]:
                if v == goal:
                    return dist
                seen[v] = 1
                append(v)
            v = u + 1
            if not seen[v]:
                if v == goal:
                    return dist
                seen[v] = 1
                append(v)
            v = u - width
            if not seen[v]:
                if v == goal:
                    return dist
                seen[v] = 1
                append(v)
            v = u + width
            if not seen[v]:
                if v == goal:
                    return dist
                seen[v] = 1
                append(v)
        level_end = len(queue)
    return -1


def bit_bfs(seg, width, start, goal, cells):
    """Bidirectional bit-parallel BFS: one big int is the whole grid,
    newline = wall bit. Returns None when both frontiers stay narrow on a
    large winding maze, where per-cell BFS is faster; caller falls back.
    """
    n = len(seg)
    fa = 1 << (n - 1 - start)
    fb = 1 << (n - 1 - goal)
    va = fa
    vb = fb
    open_mask = int(seg.translate(BITS), 2) & ~fa & ~fb
    da = db = 0
    while fa and fb:
        ea = (fa << 1) | (fa >> 1) | (fa << width) | (fa >> width)
        da += 1
        if ea & vb:
            return da + db
        fa = ea & open_mask
        open_mask ^= fa
        va |= fa
        if not fa:
            break
        eb = (fb << 1) | (fb >> 1) | (fb << width) | (fb >> width)
        db += 1
        if eb & va:
            return da + db
        fb = eb & open_mask
        open_mask ^= fb
        vb |= fb
        if da == 20 and cells > 6000 and fa.bit_count() + fb.bit_count() <= 8:
            return None
    return -1


def solve_maze(seg, rows, cols):
    width = cols + 1
    start = seg.find(b"S")
    goal = seg.find(b"E")
    cells = rows * cols
    walls = seg.count(b"#")
    if (cells > 6000 and walls * 25 > cells * 11) or (
        cells > 2500 and walls * 2 > cells
    ):
        # Large corridor maze (wall density above 44%, or above 50% at
        # medium size): per-cell BFS wins over bit-parallel expansion.
        return cell_bfs(seg, width, start, goal)
    ans = bit_bfs(seg, width, start, goal, cells)
    if ans is None:
        return cell_bfs(seg, width, start, goal)
    return ans


def solve(data):
    pos = data.find(b"\n")
    total = int(data[:pos])
    pos += 1
    out = []
    for _ in range(total):
        sp = data.find(b" ", pos)
        nl = data.find(b"\n", sp)
        rows = int(data[pos:sp])
        cols = int(data[sp + 1:nl])
        pos = nl + 1
        end = pos + rows * (cols + 1)
        out.append(str(solve_maze(data[pos:end], rows, cols)))
        pos = end
    return "\n".join(out) + "\n"


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as fh:
        data = fh.read()
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out_name, "w") as fh:
        fh.write(solve(data))


if __name__ == "__main__":
    main()
