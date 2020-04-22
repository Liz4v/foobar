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
import collections
import copy

import enum


class Cell(enum.Enum):
    space = "."
    unknown = "x"
    gas = "O"

    @classmethod
    def make(cls, value):
        return value if isinstance(value, Cell) else cls.gas if value else cls.space


def solution(g):
    grid = Grid(len(g[0]), len(g), g)
    for grid in grid.generate_partial_parent_grids():
        grid.print_lines()
    return len(g)


class Key(collections.namedtuple("Key", ("x", "y"))):
    @classmethod
    def validate(cls, key, width, height):
        if not isinstance(key, Key):
            key = Key(*key)
        assert 0 <= key.x < width
        assert 0 <= key.y < height
        return key

    def parents(self):
        yield self
        yield self.right
        down = self.down
        yield down
        yield down.right

    @property
    def up(self):
        return Key(self.x, self.y - 1)

    @property
    def down(self):
        return Key(self.x, self.y + 1)

    @property
    def right(self):
        return Key(self.x + 1, self.y)

    @property
    def left(self):
        return Key(self.x - 1, self.y)

    def children(self, grid):
        if self.y > 0:
            up = self.up
            if self.x > 0:
                yield up.left
            if self.x < grid.w:
                yield up
        if self.y > grid.h:
            if self.x > 0:
                yield self.left
            if self.x < grid.w:
                yield self

    def forward(self, grid):
        candidate = self.right
        if candidate.x != grid.w:
            return candidate
        candidate = Key(0, self.y + 1)
        if candidate.y != grid.h:
            return candidate
        return None


class Grid(object):
    def __init__(self, width, height, contents):
        self.w = width
        self.h = height
        traverse = isinstance(contents, list)
        self.g = [[Cell.make(contents[y][x] if traverse else contents) for x in range(width)] for y in range(height)]

    def __setitem__(self, key, value):
        key = Key.validate(key, self.w, self.h)
        self.g[key.y][key.x] = value

    def __getitem__(self, key):
        key = Key.validate(key, self.w, self.h)
        return self.g[key.y][key.x]

    def __len__(self):
        return self.w * self.h

    def __repr__(self):
        return "<Grid %dx%d>" % (self.w, self.h)

    def print_lines(self):
        print repr(self)
        for line in self.g:
            print "".join(cell.value for cell in line)

    def to_next_grid(self):
        if self.h < 2 or self.w < 2:
            return None  # too small!
        w, h = self.w - 1, self.h - 1
        new = Grid(w, h, [
            [
                sum(bool(self[parent_key]) for parent_key in Key(x, y).parents()) == 1
                for x in range(w)
            ]
            for y in range(h)
        ])
        return new

    def iterate_until_collapse(self):
        grid = self
        while grid:
            yield grid
            grid = grid.to_next_grid()

    def generate_partial_parent_grids(self):
        """ Partial parent grids are grids that have the correct values that yield the "True" cells,
            but not necessarily for the "False" cells just yet. """
        coords_with_true = [(x, y) for y in range(self.h) for x in range(self.w) if self[x, y]]

        def fn(grid, key):  # recursive function to fill parent grids
            """ :type grid: Grid
                :type key: Key
                :rtype collections.Iterable[Grid] """
            if not key:
                yield grid

            positions = grid.pos4(*coords_with_true[i])
            if any(grid.buffer[p] is True for p in positions):
                for p in positions:
                    if grid.buffer[p] is Cell.unknown:
                        grid.buffer[p] = False
                for sub_grid in fn(grid, i + 1):
                    yield sub_grid

            for p1 in positions:
                if grid.buffer[p1] is Cell.unknown:
                    better = copy.deepcopy(grid)
                    for p2 in positions:
                        better.buffer[p2] = p1 == p2
                    for sub_grid in fn(better, i + 1):
                        yield sub_grid

        return fn(Grid(self.w + 1, self.h + 1, Cell.unknown), Key(0, 0))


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
