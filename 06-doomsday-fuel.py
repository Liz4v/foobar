"""
New challenge "Doomsday Fuel" added to your home folder.
Time to solve: 96 hours.

Doomsday Fuel
=============

Making fuel for the LAMBCHOP's reactor core is a tricky process because of the exotic matter involved. It starts as raw
ore, then during processing, begins randomly changing between forms, eventually reaching a stable form. There may be
multiple stable forms that a sample could ultimately reach, not all of which are useful as fuel.

Commander Lambda has tasked you to help the scientists increase fuel creation efficiency by predicting the end state of
a given ore sample. You have carefully studied the different structures that the ore can take and which transitions it
undergoes. It appears that, while random, the probability of each structure transforming is fixed. That is, each time
the ore is in 1 state, it has the same probabilities of entering the next state (which might be the same state).  You
have recorded the observed transitions in a matrix. The others in the lab have hypothesized more exotic forms that the
ore can become, but you haven't seen all of them.

Write a function solution(m) that takes an array of array of nonnegative ints representing how many times that state has
gone to the next state and return an array of ints for each terminal state giving the exact probabilities of each
terminal state, represented as the numerator for each state, then the denominator for all of them at the end and in
simplest form. The matrix is at most 10 by 10. It is guaranteed that no matter which state the ore is in, there is a
path from that state to a terminal state. That is, the processing will always eventually end in a stable state. The ore
starts in state 0. The denominator will fit within a signed 32-bit integer during the calculation, as long as the
fraction is simplified regularly.

For example, consider the matrix m:
[
  [0,1,0,0,0,1],  # s0, the initial state, goes to s1 and s5 with equal probability
  [4,0,0,3,2,0],  # s1 can become s0, s3, or s4, but with different probabilities
  [0,0,0,0,0,0],  # s2 is terminal, and unreachable (never observed in practice)
  [0,0,0,0,0,0],  # s3 is terminal
  [0,0,0,0,0,0],  # s4 is terminal
  [0,0,0,0,0,0],  # s5 is terminal
]
So, we can consider different paths to terminal states, such as:
s0 -> s1 -> s3
s0 -> s1 -> s0 -> s1 -> s0 -> s1 -> s4
s0 -> s1 -> s0 -> s5
Tracing the probabilities of each, we find that
s2 has probability 0
s3 has probability 3/14
s4 has probability 1/7
s5 has probability 9/14
So, putting that together, and making a common denominator, gives an answer in the form of
[s2.numerator, s3.numerator, s4.numerator, s5.numerator, denominator] which is
[0, 3, 2, 9, 14].

Test cases
==========
[[0, 2, 1, 0, 0],
 [0, 0, 0, 3, 4],
 [0, 0, 0, 0, 0],
 [0, 0, 0, 0, 0],
 [0, 0, 0, 0, 0]]: [7, 6, 8, 21]
[[0, 1, 0, 0, 0, 1],
 [4, 0, 0, 3, 2, 0],
 [0, 0, 0, 0, 0, 0],
 [0, 0, 0, 0, 0, 0],
 [0, 0, 0, 0, 0, 0],
 [0, 0, 0, 0, 0, 0]]: [0, 3, 2, 9, 14]
"""
from fractions import Fraction


def solution(m):
    # looked at https://www.reddit.com/r/learnmath/comments/6own4g/how_to_solve_a_recursive_probability_tree/
    # doesn't quite apply but gave me inspiration to try something

    # preprocess matrix
    for i, row in enumerate(m):
        row[i] = 0  # values at diagonal don't matter
        denominator = sum(row) or 1
        m[i] = [Fraction(c, denominator) for c in row]
        assert sum(m[i]) in (Fraction(1), Fraction(0)), "Probabilities need to sum to one or zero!"

    # mark terminal states
    is_terminal = [not any(row) for row in m]

    # simplify rows away from the bottom to the top
    for i in reversed(range(1, len(m))):
        if is_terminal[i]:
            continue
        row_i = m[i]
        for j in range(i):  # apply current row to all rows above it
            row_j = m[j]
            factor = row_j[i]
            for k in range(len(m)):  # multiply into each cell
                if k in (i, j):
                    row_j[k] = Fraction(0)
                else:
                    row_j[k] += factor * row_i[k]
            denominator = sum(row_j) or 1
            for k in range(len(m)):  # ensure we still have probabilities that add to one
                row_j[k] /= denominator

    # sanity check
    top_row = m[0]
    assert all(t or not c for c, t in zip(top_row, is_terminal)), "All nonfinal states should be zero!"
    terminal_states = [c for c, t in zip(top_row, is_terminal) if t]

    # find common denominator (kinda dumb algorithm but waddyano)
    common_denominator = 1
    stray_denominator = max(f.denominator for f in terminal_states)
    while stray_denominator > 1:
        terminal_states = [c * stray_denominator for c in terminal_states]
        common_denominator *= stray_denominator
        stray_denominator = max(f.denominator for f in terminal_states)

    return [f.numerator for f in terminal_states] + [common_denominator]


def main():
    test_cases = (
        ([[0, 2, 1, 0, 0],
          [0, 0, 0, 3, 4],
          [0, 0, 0, 0, 0],
          [0, 0, 0, 0, 0],
          [0, 0, 0, 0, 0]], [7, 6, 8, 21]),
        ([[0, 1, 0, 0, 0, 1],
          [4, 0, 0, 3, 2, 0],
          [0, 0, 0, 0, 0, 0],
          [0, 0, 0, 0, 0, 0],
          [0, 0, 0, 0, 0, 0],
          [0, 0, 0, 0, 0, 0]], [0, 3, 2, 9, 14]),
    )
    passed = 0
    for in_, expected in test_cases:
        actual = solution(in_)
        if actual == expected:
            passed += 1
        else:
            print 'expected', expected, 'actual', actual, 'input', in_
    print passed, 'passed'


if __name__ == '__main__':
    main()
