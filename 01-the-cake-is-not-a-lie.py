#!/usr/bin/python2
# Level 1 completed 2020-03-16


def solution(s):
    slice_sizes = factors(len(s))
    for size in slice_sizes:
        first = s[:size]
        if all(first == s[i:i + size] for i in range(size, len(s), size)):
            return len(s) / size
    raise ValueError()


def factors(n):
    """ Yields all factors once, in increasing order. """
    yield 1
    if n == 1:
        return
    unwind = []
    sqrt = n ** 0.5
    isqrt = int(sqrt)
    for i in xrange(2, isqrt + 1):
        if n % i == 0:
            yield i
            if i != sqrt:
                unwind.append(n / i)
    for i in reversed(unwind):
        yield i
    yield n


def main():
    cases = (
        ("abcabcabcabc", 4),
        ("abccbaabccba", 2),
        ("hehebjbjhehebjbj", 2),
        ("xxxxxx", 6),
        ("oboeoboe" * 10, 20),
    )
    for input_, expected in cases:
        actual = solution(input_)
        marker = '.' if actual == expected else 'F'
        print marker, input_, actual, expected


if __name__ == "__main__":
    main()
