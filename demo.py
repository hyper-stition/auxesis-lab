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
    print('Report one column of a hidden grid, from top to bottom.')
    print('Four independent fair bits fill the upper-left 2 by 2 block of a 3 by 3 grid.')
    print('Even parity in every row and column determines the rest: 16 equally likely grids.')
    assert best(row,ROWS) == best(col,COLS) == 1
    assert best(col,ROWS) == best(row,COLS) == F(1,2)
    print('The first clue shows a random row. The second shows a random column.')
    print('The third shows a row half the time and the full grid the other half.')
    print()
    print('Test                     One row   One column   Row or full grid')
    for task, menu in [('Report column 1', COLS[:1]), ('Choose a column', COLS)]:
        row_only, col_only = best(row, menu), best(col, menu)
        mixed = (1 + row_only) / 2
        assert mixed == F(3,4) and col_only == (F(1,2) if len(menu)==1 else 1)
        print(f'{task:<22}{float(row_only):>10.0%}{float(col_only):>13.0%}{float(mixed):>19.0%}')
    # Count errors out of 48 rather than rounding probabilities.
    x, y = binary_errors(row), binary_errors(col)
    assert len(x) == 65534 and all(u < 2*v for u,v in zip(x,y))
    print()
    print(f'With the third clue you also do better than with one column on all {len(x):,}')
    print('yes-or-no questions whose answers vary across the grids.')
    print(f'With just a row or just a column the scores tie on all {len(tests)} fixed parity tests.')


if __name__ == '__main__':
    main()
