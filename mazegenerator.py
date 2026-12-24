"""Generate, solve and export perfect mazes using only the standard library."""

from __future__ import annotations

import argparse
import random
import sys
from collections import deque

Cell = tuple[int, int]


class Maze:
    """A maze where exactly one path joins any two cells.

    Cells are (row, column). The entrance is the top-left cell and the exit
    is the bottom-right cell. The same seed always gives the same maze.
    """

    def __init__(self, rows: int, cols: int, seed: int | None = None):
        if rows < 1 or cols < 1:
            raise ValueError("rows and cols must be at least 1")
        self.rows = rows
        self.cols = cols
        self.links: dict[Cell, set[Cell]] = {
            (r, c): set() for r in range(rows) for c in range(cols)
        }
        self._carve(random.Random(seed))

    def _neighbors(self, cell: Cell) -> list[Cell]:
        r, c = cell
        around = [(r - 1, c), (r, c + 1), (r + 1, c), (r, c - 1)]
        return [n for n in around if n in self.links]

    def _carve(self, rng: random.Random) -> None:
        # Depth-first search with an explicit stack, so big mazes don't hit
        # Python's recursion limit.
        stack = [(0, 0)]
        seen = {(0, 0)}
        while stack:
            cell = stack[-1]
            options = [n for n in self._neighbors(cell) if n not in seen]
            if not options:
                stack.pop()
                continue
            nxt = rng.choice(options)
            self.links[cell].add(nxt)
            self.links[nxt].add(cell)
            seen.add(nxt)
            stack.append(nxt)

    def solve(self) -> list[Cell]:
        """Return the cells from the entrance to the exit."""
        start, end = (0, 0), (self.rows - 1, self.cols - 1)
        came_from: dict[Cell, Cell | None] = {start: None}
        queue = deque([start])
        while queue:
            cell = queue.popleft()
            if cell == end:
                break
            for n in self.links[cell]:
                if n not in came_from:
                    came_from[n] = cell
                    queue.append(n)
        path = []
        step: Cell | None = end
        while step is not None:
            path.append(step)
            step = came_from[step]
        return path[::-1]

    def to_text(self, solution: bool = False) -> str:
        path = set(self.solve()) if solution else set()
        lines = ["+" + "---+" * self.cols]
        for r in range(self.rows):
            middle, below = "|", "+"
            for c in range(self.cols):
                links = self.links[(r, c)]
                middle += " * " if (r, c) in path else "   "
                middle += " " if (r, c + 1) in links else "|"
                below += ("   " if (r + 1, c) in links else "---") + "+"
            lines += [middle, below]
        return "\n".join(lines)

    def to_svg(self, cell: int = 20, solution: bool = False) -> str:
        if cell < 1:
            raise ValueError("cell must be at least 1")
        pad = cell // 2
        width, height = self.cols * cell + 2 * pad, self.rows * cell + 2 * pad
        walls = [f"M{pad} {pad}H{pad + self.cols * cell}",
                 f"M{pad} {pad}V{pad + self.rows * cell}"]
        for (r, c), links in self.links.items():
            x, y = pad + c * cell, pad + r * cell
            if (r, c + 1) not in links:
                walls.append(f"M{x + cell} {y}v{cell}")
            if (r + 1, c) not in links:
                walls.append(f"M{x} {y + cell}h{cell}")
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}">',
            '<rect width="100%" height="100%" fill="white"/>',
        ]
        if solution:
            points = " ".join(
                f"{pad + c * cell + cell / 2:g},{pad + r * cell + cell / 2:g}"
                for r, c in self.solve()
            )
            parts.append(f'<polyline points="{points}" fill="none" stroke="crimson" '
                         f'stroke-width="{cell / 5:g}"/>')
        parts.append(f'<path d="{"".join(walls)}" fill="none" stroke="black" '
                     'stroke-width="2" stroke-linecap="square"/>')
        parts.append("</svg>")
        return "\n".join(parts)


def _positive(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a maze.")
    parser.add_argument("--rows", type=_positive, default=10)
    parser.add_argument("--cols", type=_positive, default=10)
    parser.add_argument("--seed", type=int, help="repeat the same maze")
    parser.add_argument("--solution", action="store_true", help="draw the answer")
    parser.add_argument("--svg", metavar="FILE", help="save as SVG instead of printing")
    args = parser.parse_args(argv)

    maze = Maze(args.rows, args.cols, args.seed)
    if args.svg:
        with open(args.svg, "w", encoding="utf-8") as f:
            f.write(maze.to_svg(solution=args.solution))
    else:
        print(maze.to_text(solution=args.solution))
    return 0


if __name__ == "__main__":
    sys.exit(main())
