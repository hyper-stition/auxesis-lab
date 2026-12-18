"""An exact, dependency-free experiment. Python 3.10+. No random seed."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations

ROWS = ((1, 2, 3), (4, 8, 12), (5, 10, 15))
COLS = tuple(zip(*ROWS))


def answers(world, target):
    return tuple((world & mask).bit_count() % 2 for mask in target)


def posteriors(lines):
    # Each observation leaves four equally likely worlds. Any two entries
    # determine the third, so choosing the first two costs no generality.
    groups = []
    for line in lines:
        readings = defaultdict(list)
        for x in range(16):
            readings[answers(x, line[:2])].append(x)
        groups.extend(readings.values())
    return groups


def best(groups, menu):
    # Choose the target AND its most frequent completion within each fibre.
    return F(sum(max(max(Counter(answers(x, t) for x in group).values())
                     for t in menu) for group in groups), 48)


def span(basis):
    space = {0}
    for v in basis:
        space |= {u ^ v for u in space}
    return tuple(sorted(space))


def binary_errors(groups):
    masks = [sum(1 << x for x in group) for group in groups]
    return [sum(min(c, 4-c) for m in masks if (c := (m & f).bit_count()))
            for f in range(1, 65535)]


def main():
    if not __debug__:
        raise SystemExit('Run without -O: the assertions are the experiment.')
    row, col = map(posteriors, (ROWS, COLS))
    tests = {span(b) for d in range(5) for b in combinations(range(1, 16), d)}
    assert len(tests) == 67 and all(best(row,[w]) == best(col,[w]) for w in tests)
    print('All 16 boards: tied on all 67 fixed linear target spaces.')
    assert best(row,ROWS) == best(col,COLS) == 1
    assert best(col,ROWS) == best(row,COLS) == F(1,2)
    print('Complete any row: row observer 100%, column observer 50%.')
    print('Complete any column: row observer 50%, column observer 100%.')
    # Reveal the entire world to the row observer on half the trials.
    # Count errors out of 48 rather than rounding probabilities.
    x, y = binary_errors(row), binary_errors(col)
    assert len(x) == 65534 and all(u < 2*v for u,v in zip(x,y))
    print('Reveal the full board to the row observer on half the trials:')
    print('  Strict wins on nonconstant binary answer keys: 65,534 / 65,534.')
    print('  But complete any column: 75% vs 100%.')
    print('Paper VI §8 proves the extension to all finite labels and a gap tending to one.')


if __name__ == '__main__':
    main()
