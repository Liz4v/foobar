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
from __future__ import print_function

import collections
import copy
import itertools

"""
I've given it my best shot. I only get a good answer for the top 4 test cases and I don't know why the other test cases
fail. I don't know if it's time or value. I suspect it's time, but I don't have a hint to go on, and it's too late to
refactor into a more efficient method.
"""

SPACE = "."
UNKNOWN = "x"
GAS = "O"


class Paradox(ValueError):
    pass


def solution(g):
    grid = Grid.from_tf_grid(g)
    return grid.solve()


class Key(collections.namedtuple("Key", ("x", "y"))):
    @classmethod
    def validate(cls, key, width, height):
        if not isinstance(key, Key):
            key = Key(*key)
        assert 0 <= key.x < width
        assert 0 <= key.y < height
        return key

    def parents(self):
        down = self.down
        return [self, self.right, down, down.right]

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

    def children(self, child_grid):
        if self.y > 0:
            up = self.up
            if self.x > 0:
                yield up.left
            if self.x < child_grid.w:
                yield up
        if self.y < child_grid.h:
            if self.x > 0:
                yield self.left
            if self.x < child_grid.w:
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
        """ :type width: int
            :type height: int
            :type contents: list[list[str]] """
        self.w = width
        self.h = height
        self.g = contents
        self._ternary = None

    @classmethod
    def from_tf_grid(cls, g):
        return cls(len(g[0]), len(g), [[GAS if boolean else SPACE for boolean in row] for row in g])

    def __setitem__(self, key, value):
        """ :type key: Key
            :type value: str """
        key = Key.validate(key, self.w, self.h)
        self.g[key.y][key.x] = value

    def __getitem__(self, key):
        """ :type key: Key
            :rtype: str"""
        key = Key.validate(key, self.w, self.h)
        return self.g[key.y][key.x]

    def __len__(self):
        return self.w * self.h

    def __repr__(self):
        return "<Grid %dx%d>" % (self.w, self.h)

    def keys(self):
        return (Key(x, y) for y in range(self.h) for x in range(self.w))

    def values(self):
        return itertools.chain.from_iterable(self.g)

    def items(self):
        return zip(self.keys(), self.values())

    @property
    def ternary(self):
        """ A large ternary integer representing the grid. """
        if self._ternary is None:
            trits = (0 if v is SPACE else 1 if v is GAS else 2 for v in self.values())
            self._ternary = sum(t * 3 ** i for i, t in enumerate(trits) if t)
        return self._ternary

    def __hash__(self):
        return hash((self.w, self.h, self.ternary))

    def __eq__(self, other):
        return isinstance(other, Grid) and self.w == other.w and self.h == other.h and self.ternary == other.ternary

    def __ne__(self, other):
        return not self.__eq__(other)

    def clone(self):
        new = copy.copy(self)
        new.g = [[cell for cell in row] for row in self.g]
        new._ternary = None
        return new

    def print_lines(self):
        print(repr(self))
        for line in self.g:
            print("".join(line))

    def to_child_grid(self):
        if self.h < 2 or self.w < 2:
            return None  # too small!
        w, h = self.w - 1, self.h - 1
        contents = [
            [
                GAS if sum(self[parent_key] is GAS for parent_key in Key(x, y).parents()) == 1 else SPACE
                for x in range(w)
            ]
            for y in range(h)
        ]
        new = Grid(w, h, contents)
        return new

    def iterate_until_collapse(self):
        grid = self
        while grid:
            yield grid
            grid = grid.to_child_grid()

    def to_blank_parent(self):
        w, h = self.w + 1, self.h + 1
        return Grid(w, h, [[UNKNOWN for _ in range(w)] for _ in range(h)])

    def generate_partial_parent_grids(self):
        """ Partial parent grids are grids that have the correct values that yield the "True" cells,
            but not necessarily for the "False" cells just yet. """
        return self.recursively_generate_partial_parent_grids(Key(0, 0), self.to_blank_parent())

    def recursively_generate_partial_parent_grids(self, key, parent):
        """ :type key: Key
            :type parent: Grid
            :rtype collections.Iterable[Grid] """
        try:
            while key and self.parent_grid_recursion_continues_linearly(key, parent):
                key = key.forward(self)
        except Paradox:
            return
        if not key:
            yield parent
            return  # this is the base of the recursion

        for parent_key in key.parents():
            if parent[parent_key] is UNKNOWN:
                new = parent.clone()
                new[parent_key] = GAS
                try:
                    new.enforce_consistency_starting_at(parent_key, self)
                except Paradox:
                    continue
                for sub_grid in self.recursively_generate_partial_parent_grids(key, new):
                    yield sub_grid

    def parent_grid_recursion_continues_linearly(self, key, parent):
        """ :type key: Key
            :type parent: Grid """
        fill_target = parent.what_can_we_fill_unknowns_for_target(key, self[key])
        if self[key] is not GAS:
            return True
        return fill_target is not UNKNOWN

    def what_can_we_fill_unknowns_for_target(self, child_key, child_target):
        """ Just do some checks. The order must be
            (1) check for a paradox (impossible to reach target)
            (2) check for the presence of any unknowns to be filled out  (return None if there isn't)
            (3) follow the rules for target and return what we can deterministically set unknowns to
            :type child_key: Key
            :type child_target: str
            :rtype: str """
        spaces, unknowns, gases = (sum(self[k] is c for k in child_key.parents()) for c in (SPACE, UNKNOWN, GAS))
        if child_target is GAS:
            # parent must have exactly one gas
            if unknowns == 0:
                if gases != 1:
                    raise Paradox()
                return None
            elif gases > 1:
                raise Paradox()
            elif gases == 1:
                return SPACE
            elif unknowns == 1:
                return GAS
            else:
                return UNKNOWN  # inconclusive
        elif child_target is SPACE:
            # parent must have either 0 or >=2 gas
            if unknowns == 0:
                if gases == 1:
                    raise Paradox()
                return None
            elif unknowns != 1:
                return UNKNOWN  # inconclusive
            elif gases == 1:
                return GAS
            elif gases == 0:
                return SPACE
            else:
                return UNKNOWN  # inconclusive
        else:
            raise ValueError("Invalid child grid cell:", child_target)

    def enforce_consistency_starting_at(self, key, child_grid):
        """ :type key: Key
            :type child_grid: Grid """
        queue = set(key.children(child_grid))
        while queue:
            child_key = queue.pop()
            set_unknowns_to = self.what_can_we_fill_unknowns_for_target(child_key, child_grid[child_key])
            if set_unknowns_to is GAS or set_unknowns_to is SPACE:
                for key in child_key.parents():
                    if self[key] is UNKNOWN:
                        self[key] = set_unknowns_to
                        queue.update(key.children(child_grid))

    def brute_force_generate_for_child(self, child_grid, key=Key(0, 0), seen=None):
        """ :type child_grid: Grid
            :type key: Key
            :type seen: set
            :rtype: collections.Iterable[Grid] """
        while key and self[key] is not UNKNOWN:
            key = key.forward(self)
        if not key:
            yield self
            return

        if seen is None:
            seen = set()
        for value in (SPACE, GAS):
            new = self.clone()
            new[key] = value
            try:
                new.enforce_consistency_starting_at(key, child_grid)
            except Paradox:
                continue
            if new.ternary in seen:
                continue
            seen.add(new.ternary)
            for result in new.brute_force_generate_for_child(child_grid, key, seen):
                yield result

    def solve(self):
        return sum(
            1
            for partial_parent in self.generate_partial_parent_grids()
            for _ in partial_parent.brute_force_generate_for_child(self)
        )


def preset_test_cases():
    test_cases = (
        """OO.O.O.OO.
           OO....OOO.
           OO.......O
           .O....OO..                                         11567""",
        """O.O
           .O.
           O.O                                                    4""",
        """O.O..OOO
           O.O...O.
           OOO...O.
           O.O...O.
           O.O..OOO                                             254""",
        "  O                                                      4",
        "  .                                                     12",
        "  OO                                                     6",
        "  ..                                                    38",
        "  O.                                                    10",
        "  .O                                                    10",
        """OO
           OO                                                     8""",
        """OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO
           O.OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO
           OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO     4""",
    )
    passed = 0
    for string in test_cases:
        grid_list = string.split()
        try:
            expected = int(grid_list.pop())
        except ValueError:
            continue
        actual = solution(grid_list)
        if actual == expected:
            passed += 1
        elif expected < 0:
            print(actual, *grid_list)
        else:
            print("expected", expected, "actual", actual)
    print(passed, "passed")


def solution_from_someone_else_i_found_on_github(g):
    transposed = list(zip(*g))
    width = len(transposed[0])
    lines = [sum([1 << i if col else 0 for i, col in enumerate(row)]) for row in transposed]
    potential_parent_pairs = collections.defaultdict(set)
    lines_set = set(lines)
    for c1 in range(1 << (width + 1)):
        for c2 in range(1 << (width + 1)):
            n1 = c1 & ~(1 << width)
            n2 = c2 & ~(1 << width)
            n3 = c1 >> 1
            n4 = c2 >> 1
            child_row = (
                (n1 & ~n2 & ~n3 & ~n4) | (~n1 & n2 & ~n3 & ~n4) | (~n1 & ~n2 & n3 & ~n4) | (~n1 & ~n2 & ~n3 & n4)
            )
            if child_row in lines_set:
                potential_parent_pairs[child_row, c1].add(c2)
    prev_row = {i: 1 for i in range(1 << (width + 1))}
    for row in lines:
        next_row = collections.defaultdict(int)
        for c1 in prev_row:
            for c2 in potential_parent_pairs[row, c1]:
                next_row[c2] += prev_row[c1]
        prev_row = next_row
    return sum(prev_row.values())


if __name__ == "__main__":
    preset_test_cases()
