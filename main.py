"""Bidirectional BFS solver for 64 grid mazes.

Entry point for make.fun 64-Maze Blitz. Reads one batch of mazes and
writes the fewest steps from S to E for each, or -1 if unreachable.

Input/output: when the grader mounts /input/<id>.in, read that file and
write /output/<id>.out. Otherwise (local sample check) read stdin and
write stdout.

Method: build a flat grid padded with a wall border, so a neighbour
step never leaves the grid. Search from both ends at once, always
expanding the smaller frontier, and stop as soon as the two searches
meet. Each cell is visited at most once per side, and the meeting
distance is the sum of the two side depths.
"""

import glob
import os
import sys


def solve_one(rows, nrows, ncols, table):
    """Fewest steps S -> E in one maze, or -1."""
    width = ncols + 2
    total = (nrows + 2) * width
    grid = bytearray(total)
    start = -1
    goal = -1
    for ri, row in enumerate(rows):
        base = (ri + 1) * width + 1
        grid[base:base + ncols] = row.translate(table)
        j = row.find(b"S")
        if j >= 0:
            start = base + j
        j = row.find(b"E")
        if j >= 0:
            goal = base + j
    if start < 0 or goal < 0:
        return -1
    # mark: 0 unseen, 1 reached from start, 2 reached from goal
    mark = bytearray(total)
    mark[start] = 1
    mark[goal] = 2
    dist_s = [-1] * total
    dist_t = [-1] * total
    dist_s[start] = 0
    dist_t[goal] = 0
    front = [start]
    back = [goal]
    while front and back:
        if len(front) <= len(back):
            nxt = []
            add = nxt.append
            for p in front:
                nd = dist_s[p] + 1
                for d in (-1, 1, -width, width):
                    q = p + d
                    if not grid[q]:
                        continue
                    if mark[q] == 2:
                        return nd + dist_t[q]
                    if not mark[q]:
                        mark[q] = 1
                        dist_s[q] = nd
                        add(q)
            front = nxt
        else:
            nxt = []
            add = nxt.append
            for p in back:
                nd = dist_t[p] + 1
                for d in (-1, 1, -width, width):
                    q = p + d
                    if not grid[q]:
                        continue
                    if mark[q] == 1:
                        return nd + dist_s[q]
                    if not mark[q]:
                        mark[q] = 2
                        dist_t[q] = nd
                        add(q)
            back = nxt
    return -1


def main():
    inputs = glob.glob("/input/*")
    if inputs:
        data = open(inputs[0], "rb").read().splitlines()
        out_path = "/output/" + os.path.splitext(
            os.path.basename(inputs[0]))[0] + ".out"
        os.makedirs("/output", exist_ok=True)
    else:
        data = sys.stdin.buffer.read().splitlines()
        out_path = None
    # 1 = open, 0 = wall ('#')
    table = bytes(0 if j == 35 else 1 for j in range(256))
    answers = []
    i = 0
    total = int(data[i])
    i += 1
    for _ in range(total):
        r, c = map(int, data[i].split())
        i += 1
        answers.append(str(solve_one(data[i:i + r], r, c, table)))
        i += r
    text = "\n".join(answers) + "\n"
    if out_path:
        with open(out_path, "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
