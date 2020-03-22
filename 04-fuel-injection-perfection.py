"""
foobar:~/ ekevoo$ request
Requesting challenge...
As Commander Lambda's personal assistant, you get to deal with all of the paperwork involved in running a space station big enough to house the LAMBCHOP. And you thought Bunny HQ had too much bureaucracy...
New challenge "Fuel Injection Perfection" added to your home folder.
Time to solve: 96 hours.
foobar:~/ ekevoo$ cd fuel-injection-perfection/
foobar:~/fuel-injection-perfection ekevoo$ cat readme.txt
Fuel Injection Perfection
=========================

Commander Lambda has asked for your help to refine the automatic quantum antimatter fuel injection system for her
LAMBCHOP doomsday device. It's a great chance for you to get a closer look at the LAMBCHOP - and maybe sneak in a bit of
sabotage while you're at it - so you took the job gladly.

Quantum antimatter fuel comes in small pellets, which is convenient since the many moving parts of the LAMBCHOP each
need to be fed fuel one pellet at a time. However, minions dump pellets in bulk into the fuel intake. You need to figure
out the most efficient way to sort and shift the pellets down to a single pellet at a time.

The fuel control mechanisms have three operations:

1) Add one fuel pellet
2) Remove one fuel pellet
3) Divide the entire group of fuel pellets by 2 (due to the destructive energy released when a quantum antimatter pellet
   is cut in half, the safety controls will only allow this to happen if there is an even number of pellets)

Write a function called solution(n) which takes a positive integer as a string and returns the minimum number of
operations needed to transform the number of pellets to 1. The fuel intake control panel can only display a number up to
309 digits long, so there won't ever be more pellets than you can express in that many digits.

For example:
solution(4) returns 2: 4 -> 2 -> 1
solution(15) returns 5: 15 -> 16 -> 8 -> 4 -> 2 -> 1

Test cases
==========
Input: solution.solution('4') Output: 2
Input: solution.solution('15') Output: 5
"""
from itertools import count
from pprint import pprint


def solution(n):
    # that one is easy
    value = long(n)
    result = 0
    while value > 1L:
        if value == 3L:
            return result + 2
        result += 1
        part = int(value % 4L)
        if part == 0:
            result += 1
            value >>= 2
        elif part == 1:
            value -= 1L
        elif part == 2:
            value >>= 1
        elif part == 3:
            value += 1L
        else:
            raise ValueError()
    return result


"""
foobar:~/fuel-injection-perfection ekevoo$ submit solution.py 
Are you sure you want to submit your solution?
[Y]es or [N]o: y
Submitting solution...
Submission: SUCCESSFUL. Completed in: 37 mins, 59 secs.

Current level: 3
Challenges left to complete level: 2

Level 1: 100% [==========================================]
Level 2: 100% [==========================================]
Level 3:  33% [=============.............................]
Level 4:   0% [..........................................]
Level 5:   0% [..........................................]

Type request to request a new challenge now, or come back later.
"""


def solution2(n):
    if n == 1:
        return 0
    elif n % 2:
        return 1 + min(solution2(n + 1), solution2(n - 1))
    else:
        return 1 + solution2(n >> 1)


def main():
    test_cases = (
        ('4', 2),
        ('15', 5),
        ('3', 2),
        ('6', 3),
        ('11', 5),
        ('12', 4),
        ('13', 5),
    )
    pprint(test_cases)
    print '-', 'expected', 'actual', 'input'
    for in_, expected in test_cases:
        actual = solution(in_)
        marker = '.' if actual == expected else 'F'
        print marker, expected, actual, in_


def brute_force():
    opaaaa = []
    for i in count(1):
        if i % 100:
            print '.',
        else:
            print
            print i,
        e = solution2(i)
        if solution(i) != e:
            opaaaa.append((str(i), e))
            if len(opaaaa) > 10:
                pprint(opaaaa)
                return


if __name__ == '__main__':
    main()
