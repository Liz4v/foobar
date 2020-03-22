"""
foobar:~/ ekevoo$ request
Requesting challenge...
Rumor has it the prison guards are inexplicably fond of bananas. You're an apple person yourself, but you file the information away for future reference. You never know when you might need to bribe a guard (or three)...
New challenge "Don't Get Volunteered!" added to your home folder.
Time to solve: 72 hours.
foobar:~/ ekevoo$ cd dont-get-volunteered/
foobar:~/dont-get-volunteered ekevoo$ cat
solution.py    readme.txt    constraints.txt    Solution.java
foobar:~/dont-get-volunteered ekevoo$ cat readme.txt
Don't Get Volunteered!
======================

As a henchman on Commander Lambda's space station, you're expected to be resourceful, smart, and a quick thinker. It's
not easy building a doomsday device and capturing bunnies at the same time, after all! In order to make sure that
everyone working for her is sufficiently quick-witted, Commander Lambda has installed new flooring outside the henchman
dormitories. It looks like a chessboard, and every morning and evening you have to solve a new movement puzzle in order
to cross the floor. That would be fine if you got to be the rook or the queen, but instead, you have to be the knight.
Worse, if you take too much time solving the puzzle, you get "volunteered" as a test subject for the LAMBCHOP doomsday
device!

To help yourself get to and from your bunk every day, write a function called solution(src, dest) which takes in two
parameters: the source square, on which you start, and the destination square, which is where you need to land to solve
the puzzle.  The function should return an integer representing the smallest number of moves it will take for you to
travel from the source square to the destination square using a chess knight's moves (that is, two squares in any
direction immediately followed by one square perpendicular to that direction, or vice versa, in an "L" shape).  Both the
source and destination squares will be an integer between 0 and 63, inclusive, and are numbered like the example
chessboard below:

-------------------------
| 0| 1| 2| 3| 4| 5| 6| 7|
-------------------------
| 8| 9|10|11|12|13|14|15|
-------------------------
|16|17|18|19|20|21|22|23|
-------------------------
|24|25|26|27|28|29|30|31|
-------------------------
|32|33|34|35|36|37|38|39|
-------------------------
|40|41|42|43|44|45|46|47|
-------------------------
|48|49|50|51|52|53|54|55|
-------------------------
|56|57|58|59|60|61|62|63|
-------------------------

Test cases
solution.solution(0, 1) Output: 3
solution.solution(19, 36) Output: 1

Standard libraries are supported except for bz2, crypt, fcntl, mmap, pwd, pyexpat, select, signal, termios, thread,
time, unicodedata, zipimport, zlib.
Your solution must be under 32000 characters in length including new lines and and other non-printing characters.
"""
import math
from pprint import pprint


def solution(src, dest):
    # adapted from https://math.stackexchange.com/a/1137144
    dx = abs((src % 8) - (dest % 8))
    dy = abs((src / 8) - (dest / 8))
    if src in (0, 7, 56, 63) and dx == dy == 1:
        return 4
    elif dx == dy == 2:
        return 4
    elif dx + dy == 1:
        return 3
    else:
        m = int(math.ceil(max(dx / 2.0, dy / 2.0, (dx + dy) / 3.0)))
        m += ((m + dx + dy) % 2)
        return m


def main():
    test_cases = (
        (0, 1, 3),
        (19, 36, 1),
        (0, 9, 4),
        (20, 29, 2),
    )
    pprint(test_cases)
    print '-', 'expected', 'actual', 'input'
    for in1, in2, expected in test_cases:
        actual = solution(in1, in2)
        marker = '.' if actual == expected else 'F'
        print marker, expected, actual, (in1, in2)


"""
foobar:~/dont-get-volunteered ekevoo$ submit solution.py 
Are you sure you want to submit your solution?
[Y]es or [N]o: y
Submitting solution...
Awesome! Commander Lambda was so impressed by your efforts that she's made you her personal assistant. You'll be helping
her directly with her work, which means you'll have access to all of her files-including the ones on the LAMBCHOP
doomsday device. This is the chance you've been waiting for. Can you use your new access to finally topple Commander
Lambda's evil empire?
Submission: SUCCESSFUL. Completed in: 34 mins, 11 secs.

Level 2 complete
You are now on level 3
Challenges left to complete level: 3
"""

if __name__ == "__main__":
    main()
