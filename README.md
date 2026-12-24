# mazegenerator

Generates mazes, solves them, and saves them as text or SVG. One Python file,
no dependencies. Needs Python 3.9 or newer.

```bash
python3 mazegenerator.py --rows 15 --cols 20
python3 mazegenerator.py --seed 7 --solution
python3 mazegenerator.py --rows 30 --cols 30 --svg maze.svg
```

From Python:

```python
from mazegenerator import Maze

maze = Maze(10, 10, seed=7)
print(maze.to_text(solution=True))
```

Every maze has exactly one path between any two cells. The entrance is the
top-left cell and the exit is the bottom-right.

## Tests

```bash
python3 -m unittest discover tests
```

Built with help from Claude. MIT licensed.
