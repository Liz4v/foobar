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
    distances = [Fraction(a - b) for a, b in zip(pegs[1:], pegs[:-1])]
    size = len(distances)
    # build linear system matrix
    coefficients_matrix = [[Fraction(0) for _ in range(size)] for _ in range(size)]
    for i in range(size):
        coefficients_matrix[i][i] = Fraction(1)
        coefficients_matrix[i][(i + 1) % size] += 1
    coefficients_matrix[0][0] += 1  # ensures correct ratio between first and last gear
    try:
        radii = solve_linear_system(coefficients_matrix, distances)
    except ZeroDivisionError:
        return [-1, -1]
    # weed out too-small gears, also impossible systems will include at least one zero/negative radius
    if any(i < 1 for i in radii):
        return [-1, -1]
    result = radii[0] * 2
    return [result.numerator, result.denominator]


def solve_linear_system(coefficients_matrix, free_terms_list):
    # Adapted from https://integratedmlai.com/system-of-equations-solution/
    am, bm, n = [list(r) for r in coefficients_matrix], list(free_terms_list), len(coefficients_matrix)
    for fd in range(n):  # focus diagonal
        fd_scaler = Fraction(1, am[fd][fd])
        # FIRST scale fd row with fd inverse
        for j in range(n):
            am[fd][j] *= fd_scaler
        bm[fd] *= fd_scaler
        # SECOND operate on all rows except fd row
        for i in range(n):
            if i == fd:
                continue  # skip fd row
            cr_scaler = am[i][fd]  # current row
            for j in range(n):  # cr - cr_scaler * fd_row
                am[i][j] -= cr_scaler * am[fd][j]
            bm[i] -= cr_scaler * bm[fd]
    print_linear_system(coefficients_matrix, bm, free_terms_list)
    verification = matrix_multiply(coefficients_matrix, [[i] for i in bm])
    assert verification == [[i] for i in free_terms_list]
    return bm


def matrix_multiply(a, b):
    rows_a, cols_a = len(a), len(a[0])
    rows_b, cols_b = len(b), len(b[0])
    assert cols_a == rows_b, "size mismatch at matrix multiplication"
    return [[sum(a[i][ii] * b[ii][j] for ii in range(cols_a)) for j in range(cols_b)] for i in range(rows_a)]


def print_linear_system(m, n, o):
    for row, n_, o_ in zip(m, n, o):
        r = ["%3s/%-3s" % (f.numerator, '' if f.denominator == 1 else f.denominator) for f in row + [n_, o_]]
        r.insert(0, "[")
        r.insert(len(r) - 2, "] * [")
        r.insert(len(r) - 1, "] = [")
        r.append("]")
        print " ".join(r)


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
