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
import copy
import itertools


def solution(g):
    grid = Grid.from_grid(g)
    while grid:
        grid.print_lines()
        grid = grid.to_next_grid()
    return len(g)


SET_ONE_BIT = (1, 2, 4, 8, 16, 32, 64, 128)
RESET_ONE_BIT = tuple(~b & 255 for b in SET_ONE_BIT)
BYTE_TO_BITMAP = tuple("".join("O" if byte & b else "." for b in SET_ONE_BIT) for byte in range(256))
BIT_PAIRS = tuple(i | j for i, j in zip(SET_ONE_BIT[:-1], SET_ONE_BIT[1:]))


class Grid:
    def __init__(self, width, height):
        self.w = width
        self.page = width / 8 + 1  # page: byte width of each row. we need at least one bit for elbow room.
        self.h = height
        self.b = bytearray(height * self.page + 1)  # buffer, or bitmap. the +1 is also elbow room.

    @staticmethod
    def from_grid(g):
        grid = Grid(len(g[0]), len(g))
        for y, row in enumerate(g):
            for x, cell in enumerate(row):
                if cell:
                    grid[x, y] = True
        return grid

    def __setitem__(self, key, value):
        x, y = key
        byte = y * self.page + x / 8
        bit = x % 8
        if value:
            self.b[byte] |= SET_ONE_BIT[bit]
        else:
            self.b[byte] &= RESET_ONE_BIT[bit]

    def __getitem__(self, key):
        x, y = key
        byte = y * self.page + x / 8
        bit = x % 8
        return bool(self.b[byte] & SET_ONE_BIT[bit])

    def __nonzero__(self):
        return bool(self.w and self.h)

    def to_lines(self):
        all_parts = iter(BYTE_TO_BITMAP[b] for b in itertools.islice(self.b, self.page * self.h))
        for line_parts in iter(lambda: tuple(itertools.islice(all_parts, self.page)), ()):
            yield "".join(line_parts)[:self.w]

    def print_lines(self):
        print repr(self)
        for line in self.to_lines():
            print line

    def clone(self):
        clone = copy.copy(self)
        clone.b = bytearray(self.b)
        return clone

    def to_next_grid(self):
        if self.h >= 2 and self.w >= 2:
            return self.clone()._reduce_to_next_grid()
        else:
            return None  # too small!

    def _reduce_to_next_grid(self):
        self.h -= 1
        self.w -= 1
        # this is the loop that requires all the elbow room we made before.
        for i1, i2 in zip(range(self.page * self.h), itertools.count(self.page)):
            byte_pair = self.b[i1], self.b[i2]
            # handle the easy cases first
            for bit in range(7):
                four_bits = sorted(by & BIT_PAIRS[bit] for by in byte_pair)
                if four_bits[0] == 0 and four_bits[1] in SET_ONE_BIT:
                    self.b[i1] |= SET_ONE_BIT[bit]
                else:
                    self.b[i1] &= RESET_ONE_BIT[bit]
            # boundary case: each bit resides in a different byte. just count the nonzeroes.
            last_bit = (byte_pair[0] & SET_ONE_BIT[7], self.b[i1 + 1] & SET_ONE_BIT[0],
                        byte_pair[1] & SET_ONE_BIT[7], self.b[i2 + 1] & SET_ONE_BIT[0])
            if sum(map(bool, last_bit)) == 1:  # False+True==1; True+True==2.
                self.b[i1] |= SET_ONE_BIT[7]
            else:
                self.b[i1] &= RESET_ONE_BIT[7]
        # discard the last line
        self.b = self.b[:-self.page]
        self.b[-1] = 0  # the trailing byte must always be zero
        # clear the last column
        reset_mask = RESET_ONE_BIT[self.w % 8]
        for i in range(self.page - 1, self.h * self.page, self.page):
            self.b[i] &= reset_mask
        # do we need to reduce the buffer horizontally, too?
        if self.w % 8 == 7:
            generator = (self.b[i:i + self.page - 1] for i in range(0, self.h * self.page, self.page))
            self.b = reduce(bytearray.__add__, generator) + b'\0'
            self.page -= 1
        return self

    def __repr__(self):
        return "<%dx%d Grid, %d bytes>" % (self.w, self.h, len(self.b))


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
