"""
Expanding Nebula
================

You've escaped Commander Lambda's exploding space station along with numerous escape pods full of bunnies. But - oh no!
- one of the escape pods has flown into a nearby nebula, causing you to lose track of it. You start monitoring the
nebula, but unfortunately, just a moment too late to find where the pod went. However, you do find that the gas of the
steadily expanding nebula follows a simple pattern, meaning that you should be able to determine the previous state of
the gas and narrow down where you might find the pod.

From the scans of the nebula, you have found that it is very flat and distributed in distinct patches, so you can model
it as a 2D grid. You find that the current existence of gas in a cell of the grid is determined exactly by its 4 nearby
cells, specifically, (1) that cell, (2) the cell below it, (3) the cell to the right of it, and (4) the cell below and
to the right of it. If, in the current state, exactly 1 of those 4 cells in the 2x2 block has gas, then it will also
have gas in the next state. Otherwise, the cell will be empty in the next state.

For example, let's say the previous state of the grid (p) was:
.O..
..O.
...O
O...

To see how this grid will change to become the current grid (c) over the next time step, consider the 2x2 blocks of
cells around each cell.  Of the 2x2 block of [p[0][0], p[0][1], p[1][0], p[1][1]], only p[0][1] has gas in it, which
means this 2x2 block would become cell c[0][0] with gas in the next time step:
.O -> O
..

Likewise, in the next 2x2 block to the right consisting of [p[0][1], p[0][2], p[1][1], p[1][2]], two of the containing
cells have gas, so in the next state of the grid, c[0][1] will NOT have gas:
O. -> .
.O

Following this pattern to its conclusion, from the previous state p, the current state of the grid c will be:
O.O
.O.
O.O

Note that the resulting output will have 1 fewer row and column, since the bottom and rightmost cells do not have a cell
below and to the right of them, respectively.

Write a function solution(g) where g is an array of array of bools saying whether there is gas in each cell (the current
scan of the nebula), and return an int with the number of possible previous states that could have resulted in that grid
after 1 time step.  For instance, if the function were given the current state c above, it would deduce that the
possible previous states were p (given above) as well as its horizontal and vertical reflections, and would return 4.
The width of the grid will be between 3 and 50 inclusive, and the height of the grid will be between 3 and 9 inclusive.
The answer will always be less than one billion (10^9).
"""
import itertools


def solution(g):
    grid = Grid.from_grid(g)
    grid.print_lines()
    prev = grid.make_previous_grid()
    prev.print_lines()
    return len(g)


class Grid(object):
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.b = [0 for _ in range(width * height)]

    @classmethod
    def from_grid(cls, g):
        grid = cls(len(g[0]), len(g))
        for y, row in enumerate(g):
            for x, cell in enumerate(row):
                grid[x, y] = cell
        return grid

    def __setitem__(self, key, value):
        self.b[self._key_to_position(*key)] = value

    def __getitem__(self, key):
        return self.b[self._key_to_position(*key)]

    def _key_to_position(self, x, y):
        assert 0 <= x < self.w
        assert 0 <= y < self.h
        return y * self.w + x

    def __len__(self):
        return len(self.b)

    def __repr__(self):
        return "<Grid %dx%d>" % (self.w, self.h)

    def print_lines(self):
        print repr(self)
        all_parts = iter(_to_char(v) for v in self.b)
        for line_parts in iter(lambda: tuple(itertools.islice(all_parts, self.w)), ()):
            print "".join(line_parts)

    def _square(self, x, y):
        return (
            self._key_to_position(x, y),
            self._key_to_position(x + 1, y),
            self._key_to_position(x, y + 1),
            self._key_to_position(x + 1, y + 1),
        )

    def to_next_grid(self):
        if self.h < 2 or self.w < 2:
            return None  # too small!
        new = Grid(self.w - 1, self.h - 1)
        for y in range(new.h):
            for x in range(new.w):
                new[x, y] = sum(bool(self.b[p]) for p in self._square(x, y)) == 1
        return new

    def make_previous_grid(self):
        new = Grid(self.w + 1, self.h + 1)
        for y in range(self.h):
            for x in range(self.w):
                if self[x, y]:
                    for p in new._square(x, y):
                        new.b[p] += 1
        return new


def _to_char(value):
    if value is True:
        return "O"
    elif value is False:
        return "."
    elif isinstance(value, int):
        return str(int(value)) if value in range(10) else "-" if value < 10 else "+"
    elif value is None:
        return "x"
    elif isinstance(value, str):
        return value[0] if value else '"'
    else:
        return "?"


def main():
    test_cases = (
        ([[True, True, False, True, False, True, False, True, True, False],
          [True, True, False, False, False, False, True, True, True, False],
          [True, True, False, False, False, False, False, False, False, True],
          [False, True, False, False, False, False, True, True, False, False]], 11567),
        ([[True, False, True],
          [False, True, False],
          [True, False, True]], 4),
        ([[True, False, True, False, False, True, True, True],
          [True, False, True, False, False, False, True, False],
          [True, True, True, False, False, False, True, False],
          [True, False, True, False, False, False, True, False],
          [True, False, True, False, False, True, True, True]], 254),
    )
    passed = 0
    for grid, expected in test_cases:
        actual = solution(grid)
        if actual == expected:
            passed += 1
        else:
            print "expected", expected, "actual", actual
    print passed, "passed"


if __name__ == '__main__':
    main()
