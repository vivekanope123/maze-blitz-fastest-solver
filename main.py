"""Fastest shortest-path solver for 64 grid mazes.

Reads a batch from /input/<id>.in and writes one answer per maze to
/output/<id>.out. When /input is absent (local sample check), reads
standard input and writes to standard output instead.

Algorithm: bidirectional breadth-first search on a flat grid padded
with walls. The grid is built with bytes.translate (C speed), the
start and exit are found with bytes.find (C speed), and the search
expands the smaller frontier first. Expanding from both ends visits
roughly half the cells a one-sided search visits on open grids, and
on a pocket maze it stops as soon as the small side is exhausted.
Each cell is visited at most once from each side. Distance is the
sum of the two sides' depths when the frontiers meet.
"""

import glob
import os
import sys


def solve_maze(rows, r, c, table):
    """Return the fewest steps from S to E in one maze, or -1."""
    width = c + 2
    grid = bytearray((r + 2) * width)
    start = -1
    goal = -1
    for ri, row in enumerate(rows):
        base = (ri + 1) * width + 1
        grid[base:base + c] = row.translate(table)
        j = row.find(b"S")
        if j >= 0:
            start = base + j
        j = row.find(b"E")
        if j >= 0:
            goal = base + j
    if start < 0 or goal < 0:
        return -1
    # visited: 0 = unseen, 1 = reached from S, 2 = reached from E.
    visited = bytearray(len(grid))
    visited[start] = 1
    visited[goal] = 2
    forward = [start]
    backward = [goal]
    dist_forward = 0
    dist_backward = 0
    grid_local = grid
    visited_local = visited
    while forward and backward:
        if len(forward) <= len(backward):
            dist_forward += 1
            nxt = []
            append = nxt.append
            for p in forward:
                q = p - 1
                if grid_local[q]:
                    if visited_local[q] == 2:
                        return dist_forward + dist_backward
                    if not visited_local[q]:
                        visited_local[q] = 1
                        append(q)
                q = p + 1
                if grid_local[q]:
                    if visited_local[q] == 2:
                        return dist_forward + dist_backward
                    if not visited_local[q]:
                        visited_local[q] = 1
                        append(q)
                q = p - width
                if grid_local[q]:
                    if visited_local[q] == 2:
                        return dist_forward + dist_backward
                    if not visited_local[q]:
                        visited_local[q] = 1
                        append(q)
                q = p + width
                if grid_local[q]:
                    if visited_local[q] == 2:
                        return dist_forward + dist_backward
                    if not visited_local[q]:
                        visited_local[q] = 1
                        append(q)
            forward = nxt
        else:
            dist_backward += 1
            nxt = []
            append = nxt.append
            for p in backward:
                q = p - 1
                if grid_local[q]:
                    if visited_local[q] == 1:
                        return dist_forward + dist_backward
                    if not visited_local[q]:
                        visited_local[q] = 2
                        append(q)
                q = p + 1
                if grid_local[q]:
                    if visited_local[q] == 1:
                        return dist_forward + dist_backward
                    if not visited_local[q]:
                        visited_local[q] = 2
                        append(q)
                q = p - width
                if grid_local[q]:
                    if visited_local[q] == 1:
                        return dist_forward + dist_backward
                    if not visited_local[q]:
                        visited_local[q] = 2
                        append(q)
                q = p + width
                if grid_local[q]:
                    if visited_local[q] == 1:
                        return dist_forward + dist_backward
                    if not visited_local[q]:
                        visited_local[q] = 2
                        append(q)
            backward = nxt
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
    table = bytes(1 if j != 35 else 0 for j in range(256))
    answers = []
    i = 0
    total = int(data[i])
    i += 1
    for _ in range(total):
        r, c = map(int, data[i].split())
        i += 1
        rows = data[i:i + r]
        i += r
        answers.append(str(solve_maze(rows, r, c, table)))
    text = "\n".join(answers) + "\n"
    if out_path:
        with open(out_path, "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
