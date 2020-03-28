"""
New challenge "Escape Pods" added to your home folder.
Time to solve: 360 hours.

Escape Pods
===========

You've blown up the LAMBCHOP doomsday device and broken the bunnies out of Lambda's prison - and now you need to escape
from the space station as quickly and as orderly as possible! The bunnies have all gathered in various locations
throughout the station, and need to make their way towards the seemingly endless amount of escape pods positioned in
other parts of the station. You need to get the numerous bunnies through the various rooms to the escape pods.
Unfortunately, the corridors between the rooms can only fit so many bunnies at a time. What's more, many of the
corridors were resized to accommodate the LAMBCHOP, so they vary in how many bunnies can move through them at a time.

Given the starting room numbers of the groups of bunnies, the room numbers of the escape pods, and how many bunnies can
fit through at a time in each direction of every corridor in between, figure out how many bunnies can safely make it to
the escape pods at a time at peak.

Write a function solution(entrances, exits, path) that takes an array of integers denoting where the groups of gathered
bunnies are, an array of integers denoting where the escape pods are located, and an array of an array of integers of
the corridors, returning the total number of bunnies that can get through at each time step as an int. The entrances and
exits are disjoint and thus will never overlap. The path element path[A][B] = C describes that the corridor going from A
to B can fit C bunnies at each time step.  There are at most 50 rooms connected by the corridors and at most 2000000
bunnies that will fit at a time.

For example, if you have:
entrances = [0, 1]
exits = [4, 5]
path = [
  [0, 0, 4, 6, 0, 0],  # Room 0: Bunnies
  [0, 0, 5, 2, 0, 0],  # Room 1: Bunnies
  [0, 0, 0, 0, 4, 4],  # Room 2: Intermediate room
  [0, 0, 0, 0, 6, 6],  # Room 3: Intermediate room
  [0, 0, 0, 0, 0, 0],  # Room 4: Escape pods
  [0, 0, 0, 0, 0, 0],  # Room 5: Escape pods
]

Then in each time step, the following might happen:
0 sends 4/4 bunnies to 2 and 6/6 bunnies to 3
1 sends 4/5 bunnies to 2 and 2/2 bunnies to 3
2 sends 4/4 bunnies to 4 and 4/4 bunnies to 5
3 sends 4/6 bunnies to 4 and 4/6 bunnies to 5

So, in total, 16 bunnies could make it to the escape pods at 4 and 5 at each time step.  (Note that in this example,
room 3 could have sent any variation of 8 bunnies to 4 and 5, such as 2/6 and 6/6, but the final solution remains the
same.)

Test cases
==========
-- Python cases --
[0], [3], [[0, 7, 0, 0],
           [0, 0, 6, 0],
           [0, 0, 0, 8],
           [9, 0, 0, 0]]: 6
[0, 1], [4, 5], [[0, 0, 4, 6, 0, 0],
                 [0, 0, 5, 2, 0, 0],
                 [0, 0, 0, 0, 4, 4],
                 [0, 0, 0, 0, 6, 6],
                 [0, 0, 0, 0, 0, 0],
                 [0, 0, 0, 0, 0, 0]]: 16
"""
import collections
from itertools import izip, islice

INFINITE_CAPACITY_CORRIDOR = 50 * 2000000
EXIT = object()


def solution(entrances, exits, path):
    indices = range(len(path))
    # This is promising: https://cs.stackexchange.com/a/2480
    start, end = build_graph(entrances, exits, path)
    return sum(breadth_first_yield_path_capacities(start, end))


def build_graph(entrances, exits, path):
    indices = range(len(path))
    rooms = [Room(i) for i in indices]
    # create two virtual rooms to unify entrances and exits, also discard pointless transitions
    start, end = Room("in"), Room("out")
    for i, room in enumerate(rooms):
        if i in exits:
            room[end] = INFINITE_CAPACITY_CORRIDOR
            for j in indices:
                path[i][j] = 0
        if i in entrances:
            start[room] = INFINITE_CAPACITY_CORRIDOR
            for j in indices:
                path[j][i] = 0
        path[i][i] = 0
    # save transitions in graph
    for i, room in enumerate(rooms):
        for j, next_room in enumerate(rooms):
            corridor = path[i][j]
            if corridor and i != j:
                room[next_room] = corridor
    return start, end


def breadth_first_yield_path_capacities(start, end):
    # transcribed from wikipedia, yay!
    queue = collections.deque()
    queue.append((start,))
    while queue:
        path = queue.popleft()
        here = path[-1]
        if here is end:
            use = calculate_use(path)
            depleted_paths = consume_use(path, use)
            if depleted_paths:
                queue = collections.deque(p for p in queue if not path_contains(p, depleted_paths))
            yield use
        else:
            for there, corridor in here.iteritems():
                if corridor and there not in path:
                    queue.append(path + (there,))


class Room(dict):
    """ Keys are connected destination rooms. Values are the capacity of the corridor. """

    def __init__(self, name):
        dict.__init__(self)
        self.name = "<Room %s>" % name

    def __hash__(self):
        return hash(id(self))

    def __repr__(self):
        return self.name

    def tree(self, corridor="", indent="", seen=()):
        print indent, repr(self), str(corridor)
        if self in seen:
            return
        else:
            seen += (self,)
        indent += " "
        for k, v in self.iteritems():
            k.tree(v, indent, seen)


def calculate_use(path):
    """ Calculates the bottleneck in the found path. """
    return min(a[b] for a, b in izip(islice(path, 0, len(path) - 1), islice(path, 1, len(path))))


def consume_use(path, use):
    """ Reduces the capacity of each corridor in the path. Returns corridors that just hit full capacity. """
    depleted = {}
    for a, b in izip(islice(path, 0, len(path) - 1), islice(path, 1, len(path))):
        a[b] -= use
        if a[b] == 0:
            del a[b]
            depleted[a] = b
    return depleted


def path_contains(path, searches):
    """ Checks whether the path contain any pair represented in the searches dict. """
    iterator = iter(path)
    for room1 in iterator:
        while room1 in searches:
            room2 = next(iterator, None)
            if searches[room1] is room2:
                return True
            else:
                room1 = room2
    return False


"""
foobar:~/escape-pods ekevoo$ verify solution.py 
Verifying solution...
All test cases passed. Use submit solution.py to submit your solution
foobar:~/escape-pods ekevoo$ submit solution.py 
Are you sure you want to submit your solution?
[Y]es or [N]o: y
Submitting solution...
Submission: SUCCESSFUL. Completed in: 2 days, 1 hr, 5 mins, 49 secs.

Current level: 4
Challenges left to complete level: 1

Level 1: 100% [==========================================]
Level 2: 100% [==========================================]
Level 3: 100% [==========================================]
Level 4:  50% [=====================.....................]
Level 5:   0% [..........................................]

Type request to request a new challenge now, or come back later.
"""


def main():
    test_cases = (
        ([0], [3], [[0, 7, 0, 0],
                    [0, 0, 6, 0],
                    [0, 0, 0, 8],
                    [9, 0, 0, 0]], 6),
        ([0, 1], [4, 5], [[0, 0, 4, 6, 0, 0],
                          [0, 0, 5, 2, 0, 0],
                          [0, 0, 0, 0, 4, 4],
                          [0, 0, 0, 0, 6, 6],
                          [0, 0, 0, 0, 0, 0],
                          [0, 0, 0, 0, 0, 0]], 16),
        ([0], [1], [[0, 200],
                    [0, 0]], 200),
        ([1], [0], [[0, 0],
                    [200, 0]], 200),
        ([3], [1], [[0, 0, 9, 0, 0],
                    [0, 0, 0, 0, 0],
                    [9, 0, 0, 0, 0],
                    [7, 0, 7, 0, 7],
                    [9, 9, 9, 9, 0]], 7),
        ([0], [1], [[234, 345],
                    [123, 567]], 345),
        ([0], [3], [[0, 7, 7, 1],
                    [2, 0, 5, 6],
                    [2, 5, 0, 6],
                    [3, 3, 3, 0]], 13),
    )
    passed = 0
    for entrances, exits, path, expected in test_cases:
        actual = solution(entrances, exits, path)
        if actual == expected:
            passed += 1
        else:
            print "expected", expected, "actual", actual, "input", entrances, exits, path
    print passed, "passed"


if __name__ == "__main__":
    main()
