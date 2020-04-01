"""
New challenge "Bringing a Gun to a Guard Fight" added to your home folder.
Time to solve: 360 hours.
foobar:~/ ekevoo$ cd bringing-a-gun-to-a-guard-fight/
foobar:~/bringing-a-gun-to-a-guard-fight ekevoo$ cat readme.txt
Bringing a Gun to a Guard Fight
===============================

Uh-oh - you've been cornered by one of Commander Lambdas elite guards! Fortunately, you grabbed a beam weapon from an
abandoned guard post while you were running through the station, so you have a chance to fight your way out. But the
beam weapon is potentially dangerous to you as well as to the elite guard: its beams reflect off walls, meaning you'll
have to be very careful where you shoot to avoid bouncing a shot toward yourself!

Luckily, the beams can only travel a certain maximum distance before becoming too weak to cause damage. You also know
that if a beam hits a corner, it will bounce back in exactly the same direction. And of course, if the beam hits either
you or the guard, it will stop immediately (albeit painfully).

Write a function solution(dimensions, your_position, guard_position, distance) that gives an array of 2 integers of the
width and height of the room, an array of 2 integers of your x and y coordinates in the room, an array of 2 integers of
the guard's x and y coordinates in the room, and returns an integer of the number of distinct directions that you can
fire to hit the elite guard, given the maximum distance that the beam can travel.

The room has integer dimensions [1 < x_dim <= 1250, 1 < y_dim <= 1250]. You and the elite guard are both positioned on
the integer lattice at different distinct positions (x, y) inside the room such that [0 < x < x_dim, 0 < y < y_dim].
Finally, the maximum distance that the beam can travel before becoming harmless will be given as an integer
1 < distance <= 10000.

For example, if you and the elite guard were positioned in a room with dimensions [3, 2], your_position [1, 1],
guard_position [2, 1], and a maximum shot distance of 4, you could shoot in seven different directions to hit the elite
guard (given as vector bearings from your location): [1, 0], [1, 2], [1, -2], [3, 2], [3, -2], [-3, 2], and [-3, -2]. As
specific examples, the shot at bearing [1, 0] is the straight line horizontal shot of distance 1, the shot at bearing
[-3, -2] bounces off the left wall and then the bottom wall before hitting the elite guard with a total shot distance of
sqrt(13), and the shot at bearing [1, 2] bounces off just the top wall before hitting the elite guard with a total shot
distance of sqrt(5).

Test cases
==========
([3,2], [1,1], [2,1], 4) Output: 7
([300,275], [150,150], [185,100], 500) Output: 9
"""
from fractions import Fraction
from itertools import count

TOO_FAR = 10000 ** 2 + 1


def solution(dimensions, your_position, guard_position, distance):
    """
    We're going to traverse agent and guard virtual positions as projected through the mirrors (walls).
    All distances are going to be represented as their squares.
    :type dimensions: list[int]
    :type your_position: list[int]
    :type guard_position: list[int]
    :type distance: int
    """
    Point.dimensions = dimensions
    Point.beam_distance = distance * distance
    agent = Point(your_position)
    guard = Point(guard_position)
    MirrorProjectionsSweeper(agent, guard).sweep()
    return agent.count_bearings(guard)


class Point(object):
    dimensions = [1, 1]
    beam_distance = 0

    def __init__(self, position, original=None):
        """
        :type position: list[int]
        :type original: Point
        """
        self.original = original or self
        self.x, self.y = position
        self.targets_by_bearing = {}

    def probe(self, target):
        """
        Try to shoot at the bearing of that target. Returns whether it was a hit. Saves bearing effect.
        :type target: Point
        :rtype: bool
        """
        bx = target.x - self.x
        by = target.y - self.y
        distance = bx * bx + by * by
        if distance > self.beam_distance:
            return False  # MISS
        bearing = self.to_bearing(bx, by)
        curr_distance, _ = self.targets_by_bearing.get(bearing, (TOO_FAR, None))
        if distance >= curr_distance:
            return True  # OCCLUDED
        self.targets_by_bearing[bearing] = distance, target.original
        return True  # HIT

    @staticmethod
    def to_bearing(x, y):
        """ Converts any vector into a co-prime pair representing the bearing of that vector. """
        if y > 0:
            fraction = Fraction(x, y)
            return fraction.numerator, fraction.denominator
        elif y < 0:
            fraction = Fraction(x, -y)
            return fraction.numerator, -fraction.denominator
        else:
            bearing = 1 if x > 0 else -1 if x < 0 else 0
            return bearing, 0

    def project(self, mirror_x, mirror_y):
        """ Projects this point into a new mirrored Point. """
        if mirror_x % 2:
            new_x = self.dimensions[0] * (mirror_x + 1) - self.x
        else:
            new_x = self.dimensions[0] * mirror_x + self.x
        if mirror_y % 2:
            new_y = self.dimensions[1] * (mirror_y + 1) - self.y
        else:
            new_y = self.dimensions[1] * mirror_y + self.y
        return Point([new_x, new_y], self)

    def count_bearings(self, target):
        """ Count all bearings that hit the given target. """
        return sum(1 for _, (_, t) in self.targets_by_bearing.iteritems() if t is target)


class MirrorProjectionsSweeper:
    def __init__(self, agent, guard):
        """
        :type agent: Point
        :type guard: Point
        """
        self.agent = agent
        self.guard = guard

    def sweep(self):
        """ Sweep it all. """
        self.agent.probe(self.guard)
        self.x_sweep(0)
        self.y1_sweep(count(1))
        self.y1_sweep(count(-1, -1))

    def y1_sweep(self, iterator):
        """ Sweep Y-wards in one direction indicated by the iterator. """
        while self.x_sweep(next(iterator)):
            pass

    def x_sweep(self, y):
        """ Sweep X-wards in all directions. """
        # using "|" instead of "or" to prevent short-circuit evaluation
        return self.probe(0, y) | self.x1_sweep(y, count(1)) | self.x1_sweep(y, count(-1, -1))

    def x1_sweep(self, y, iterator):
        """ Sweep X-wards in the direction indicated by the iterator. """
        hit = False
        while self.probe(next(iterator), y):
            hit = True
        return hit

    def probe(self, x, y):
        """ Probe this mirror projection. Return whether any target was hit. """
        guard_hit = self.agent.probe(self.guard.project(x, y))
        agent_hit = self.agent.probe(self.agent.project(x, y))
        return guard_hit or agent_hit


"""
foobar:~/bringing-a-gun-to-a-guard-fight ekevoo$ submit solution.py 
Are you sure you want to submit your solution?
[Y]es or [N]o: y
Submitting solution...
Oh no! You escaped Commander Lambda's exploding space station - but so did she, and she's definitely not happy with you.
She's chasing you in her heavily-armed starfighter, while you and your bunny refugees are stuck in these lumbering
escape pods. It'll take all your wits and cleverness to escape such a hare-y situation, so you'd better hop to it!
Submission: SUCCESSFUL. Completed in: 3 days, 6 hrs, 5 mins, 27 secs.

Level 4 complete
You are now on level 5
Challenges left to complete level: 1

Level 1: 100% [==========================================]
Level 2: 100% [==========================================]
Level 3: 100% [==========================================]
Level 4: 100% [==========================================]
Level 5:   0% [..........................................]

It's dangerous to go alone! To invite a friend to try a challenge, send the link below. This is a single-use code, so
choose wisely.

Refer a friend: [link] (Unused)
Refer a friend: [link] (Unused)

Type request to request a new challenge now, or come back later.
"""


def main():
    test_cases = (
        ([3, 2], [1, 1], [2, 1], 4, 7),
        ([300, 275], [150, 150], [185, 100], 500, 9),
    )
    passed = 0
    for dimensions, your_position, guard_position, distance, expected in test_cases:
        actual = solution(dimensions, your_position, guard_position, distance)
        if actual == expected:
            passed += 1
        else:
            print "expected", expected, "actual", actual, "input", dimensions, your_position, guard_position, distance
    print passed, "passed"


if __name__ == '__main__':
    main()
