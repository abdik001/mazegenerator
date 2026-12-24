import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mazegenerator import Maze, main


class MazeTest(unittest.TestCase):
    def test_every_maze_is_perfect(self):
        # Connected with exactly cells - 1 passages means one path between any two.
        for rows, cols in [(1, 1), (1, 9), (9, 1), (8, 13)]:
            for seed in range(10):
                maze = Maze(rows, cols, seed)
                seen, todo = {(0, 0)}, [(0, 0)]
                while todo:
                    for n in maze.links[todo.pop()] - seen:
                        seen.add(n)
                        todo.append(n)
                self.assertEqual(len(seen), rows * cols)
                passages = sum(len(v) for v in maze.links.values()) // 2
                self.assertEqual(passages, rows * cols - 1)

    def test_solution_uses_open_passages(self):
        maze = Maze(12, 7, 3)
        path = maze.solve()
        self.assertEqual((path[0], path[-1]), ((0, 0), (11, 6)))
        for a, b in zip(path, path[1:]):
            self.assertIn(b, maze.links[a])

    def test_seed_repeats(self):
        self.assertEqual(Maze(9, 9, 5).to_text(), Maze(9, 9, 5).to_text())
        self.assertNotEqual(Maze(9, 9, 5).to_text(), Maze(9, 9, 6).to_text())

    def test_large_maze(self):
        self.assertEqual(Maze(150, 150, 1).solve()[-1], (149, 149))

    def test_bad_size(self):
        with self.assertRaises(ValueError):
            Maze(0, 5)

    def test_text_shape(self):
        lines = Maze(3, 4, 1).to_text().splitlines()
        self.assertEqual(len(lines), 7)
        self.assertEqual({len(line) for line in lines}, {17})

    def test_cli_writes_valid_svg(self):
        with tempfile.TemporaryDirectory() as folder:
            out = os.path.join(folder, "maze.svg")
            self.assertEqual(main(["--seed", "1", "--solution", "--svg", out]), 0)
            self.assertTrue(ET.parse(out).getroot().tag.endswith("svg"))


if __name__ == "__main__":
    unittest.main()
