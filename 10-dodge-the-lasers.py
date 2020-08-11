"""
Dodge the Lasers!
=================

Oh no! You've managed to escape Commander Lambdas collapsing space station in an escape pod with the rescued bunny
prisoners - but Commander Lambda isnt about to let you get away that easily. She's sent her elite fighter pilot squadron
after you - and they've opened fire!

Fortunately, you know something important about the ships trying to shoot you down. Back when you were still Commander
Lambdas assistant, she asked you to help program the aiming mechanisms for the starfighters. They undergo rigorous
testing procedures, but you were still able to slip in a subtle bug. The software works as a time step simulation: if it
is tracking a target that is accelerating away at 45 degrees, the software will consider the targets acceleration to be
equal to the square root of 2, adding the calculated result to the targets end velocity at each timestep. However,
thanks to your bug, instead of storing the result with proper precision, it will be truncated to an integer before
adding the new velocity to your current position.  This means that instead of having your correct position, the
targeting software will erringly report your position as sum(i=1..n, floor(i*sqrt(2))) - not far enough off to fail
Commander Lambdas testing, but enough that it might just save your life.

If you can quickly calculate the target of the starfighters' laser beams to know how far off they'll be, you can trick
them into shooting an asteroid, releasing dust, and concealing the rest of your escape.  Write a function
solution(str_n) which, given the string representation of an integer n, returns the sum of (floor(1*sqrt(2)) +
floor(2*sqrt(2)) + ... + floor(n*sqrt(2))) as a string. That is, for every number i in the range 1 to n, it adds up all
of the integer portions of i*sqrt(2).

For example, if str_n was "5", the solution would be calculated as
floor(1*sqrt(2)) +
floor(2*sqrt(2)) +
floor(3*sqrt(2)) +
floor(4*sqrt(2)) +
floor(5*sqrt(2))
= 1+2+4+5+7 = 19
so the function would return "19".

str_n will be a positive integer between 1 and 10^100, inclusive. Since n can be very large (up to 101 digits!), using
just sqrt(2) and a loop won't work. Sometimes, it's easier to take a step back and concentrate not on what you have in
front of you, but on what you don't.

Test cases
==========
Solution.solution('77') 4208
Solution.solution('5') 19

"""
from __future__ import print_function

from decimal import getcontext, Decimal, ROUND_FLOOR, ROUND_HALF_EVEN

# configure decimals
context = getcontext()
context.prec = 210
sqrt2 = Decimal(2).sqrt()


def solution(s):
    """ While researching the floor function, I found this promising: https://en.wikipedia.org/wiki/Beatty_sequence """
    natural = Decimal(s)
    result = sum_of_beatty_sequence_sqrt2(natural)
    return str(long(result))


def sum_of_beatty_sequence_sqrt2(natural):
    """ Direct transcription of https://math.stackexchange.com/a/2053713/815431 """
    if not natural:
        return 0
    prime = ((sqrt2 - 1) * natural).to_integral(ROUND_FLOOR)
    part = natural * prime + natural * (natural + 1) / 2 - prime * (prime + 1) / 2
    return part - sum_of_beatty_sequence_sqrt2(prime)


def asymptotic_solution(s):
    """
    I built that formula on my own in Excel. Handles almost 90% of the first 500 cases. Tiny errors in large cases.
    """
    natural = Decimal(s)
    result = (sqrt2 * (natural + 1) - 1) * natural / 2
    return str(long(result.to_integral(ROUND_HALF_EVEN)))


"""
YAY IT PASSED :D
"""


def dumb_solution(s):
    sequence = ((sqrt2 * n).to_integral(ROUND_FLOOR) for n in iterlong(long(s)))
    return str(sum(sequence))


def iterlong(limit):
    n = 0
    while n < limit:
        n += 1
        yield n


def main():
    print(sqrt2)
    test_cases = (
        ("77", "4208"),
        ("5", "19"),
        ("10000000000000000", "70710678118654754511152248075961"),
        (
            "10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000",
            "7071067811865475244008443621048490392848359376884740365883398689953662392310535194251937671638207863"
            "8821760123411090095254685423841027253480565451739737157454059823250037671948325191776995310741236436",
        ),
    )
    passed = 0
    for string, expected in test_cases:
        actual = solution(string)
        if actual == expected:
            passed += 1
        else:
            print("expected", expected, "actual", actual, "input", string)
    print(passed, "passed")


if __name__ == "__main__":
    main()
