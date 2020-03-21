#!/usr/bin/env python2
"""
foobar:~/ ekevoo$ request
Requesting challenge...

At least all this time spent running errands all over Commander Lambda's space station have given you a really good
understanding of the station's layout. You'll need that when you're finally ready to destroy the LAMBCHOP and rescue the
bunny prisoners.

New challenge "Gearing Up for Destruction" added to your home folder.
Time to solve: 72 hours.

foobar:~/ ekevoo$ cd gearing-up-for-destruction/
foobar:~/gearing-up-for-destruction ekevoo$ cat readme.txt
Gearing Up for Destruction
==========================

As Commander Lambda's personal assistant, you've been assigned the task of configuring the LAMBCHOP doomsday device's
axial orientation gears. It should be pretty simple - just add gears to create the appropriate rotation ratio. But the
problem is, due to the layout of the LAMBCHOP and the complicated system of beams and pipes supporting it, the pegs that
will support the gears are fixed in place.

The LAMBCHOP's engineers have given you lists identifying the placement of groups of pegs along various support beams.
You need to place a gear on each peg (otherwise the gears will collide with unoccupied pegs). The engineers have plenty
of gears in all different sizes stocked up, so you can choose gears of any size, from a radius of 1 on up. Your goal is
to build a system where the last gear rotates at twice the rate (in revolutions per minute, or rpm) of the first gear,
no matter the direction. Each gear (except the last) touches and turns the gear on the next peg to the right.

Given a list of distinct positive integers named pegs representing the location of each peg along the support beam,
write a function solution(pegs) which, if there is a solution, returns a list of two positive integers a and b
representing the numerator and denominator of the first gear's radius in its simplest form in order to achieve the goal
above, such that radius = a/b. The ratio a/b should be greater than or equal to 1. Not all support configurations will
necessarily be capable of creating the proper rotation ratio, so if the task is impossible, the function solution(pegs)
should return the list [-1, -1].

For example, if the pegs are placed at [4, 30, 50], then the first gear could have a radius of 12, the second gear could
have a radius of 14, and the last one a radius of 6. Thus, the last gear would rotate twice as fast as the first one. In
this case, pegs would be [4, 30, 50] and solution(pegs) should return [12, 1].

The list pegs will be given sorted in ascending order and will contain at least 2 and no more than 20 distinct positive
integers, all between 1 and 10000 inclusive.

Languages
=========

To provide a Java solution, edit Solution.java
To provide a Python solution, edit solution.py

Test cases
==========
Your code should pass the following test cases.
Note that it may also be run against hidden test cases not shown here.

-- Java cases --
(...)

-- Python cases --
Input:
solution.solution([4, 30, 50])
Output:
    12,1

Input:
solution.solution([4, 17, 50])
Output:
    -1,-1

Use verify [file] to test your solution and see how it does. When you are finished editing your code, use submit [file]
to submit your answer. If your solution passes the test cases, it will be removed from your home folder.

foobar:~/gearing-up-for-destruction ekevoo$ cat constraints.txt
Java
====
(...)

Python
======
Your code will run inside a Python 2.7.13 sandbox. All tests will be run by calling the solution() function.

Standard libraries are supported except for bz2, crypt, fcntl, mmap, pwd, pyexpat, select, signal, termios, thread,
time, unicodedata, zipimport, zlib.

Input/output operations are not allowed.

Your solution must be under 32000 characters in length including new lines and and other non-printing characters.

========================================================================================================================

The problem can be converted in a linear system as such:
r[0] = 2*r[n]
r[0] + r[1] = diff[1]
r[1] + r[2] = diff[2]
...
r[n-1] + r[n] = diff[n]

Which, after replacing r[0] away, can be turned into a matrix as such:
2 1 0 ... 0 0   diff[1]
0 1 1 ... 0 0   diff[2]
..... ... ...   .......
0 0 0 ... 1 1   diff[n-1]
1 0 0 ... 0 1   diff[n]

We must verify that all solutions to the linear system are >=1 before returning.
Then we return 2*diff[1] (as a fraction).
"""
from fractions import Fraction
from pprint import pprint


def solution(pegs):
    distances = [a - b for a, b in zip(pegs[1:], pegs[:-1])]
    # build linear system matrix
    matrix = []
    for index, distance in enumerate(distances):
        row = [0] * (len(distances) + 1)
        row[index] = row[index + 1] = 1
        row[-1] = distance
        matrix.append(row)
    matrix[0][0] += 1
    matrix[-1][0] += 1
    # pprint(matrix)
    try:
        solutions = solve_linear_system(matrix)
    except ZeroDivisionError:
        return [-1, -1]
    if any(i < 1 for i in solutions):
        return [-1, -1]
    result = solutions[0] * 2
    return [result.numerator, result.denominator]


def solve_linear_system(matrix):
    # Adapted from https://codegolf.stackexchange.com/a/22634/14814
    if not matrix:
        return []
    b = matrix[0]
    r = solve_linear_system([[x - Fraction(1 * y * b[0], r[0]) for x, y in zip(b[1:], r[1:])] for r in matrix[1:]])
    return [Fraction((b[-1] - sum(x * y for x, y in zip(b[1:-1], r))), b[0])] + r


def main():
    test_cases = (
        ([4, 30, 50], [12, 1]),
        ([4, 17, 50], [-1, -1]),
        ([1, 2], [-1, -1]),
        ([1000, 1001], [-1, -1]),
        ([1, 4], [2, 1]),
        ([1, 5], [8, 3]),
        ([0, 26, 46], [12, 1]),
        ([1, 4, 6], [2, 1]),
        ([1, 4, 6, 8], [2, 1]),
        ([1, 4, 6, 8, 10, 12, 14, 16, 18, 20], [2, 1]),
        ([1, 4, 6, 18, 20], [-1, -1])
    )
    pprint(test_cases)
    print '-', 'expected', 'actual', 'input'
    for input_, expected in test_cases:
        actual = solution(input_)
        marker = '.' if actual == expected else 'F'
        print marker, expected, actual, input_


if __name__ == "__main__":
    main()
