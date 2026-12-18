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
    print('On 16 grids, the two readers tie on all 67 sets of fixed parity tests.')
    assert best(row,ROWS) == best(col,COLS) == 1
    assert best(col,ROWS) == best(row,COLS) == F(1,2)
    print('Without extra help, the row reader can always report a row,')
    print('and the column reader can always report a column.')
    print('Now show the row reader the whole grid on half the rounds.')
    print('Question                      Row reader  Column reader')
    for task, menu in [('Give the first column', COLS[:1]), ('Name and give any column', COLS)]:
        row_rate = (1 + best(row, menu)) / 2
        col_rate = best(col, menu)
        assert row_rate == F(3,4) and col_rate == (F(1,2) if len(menu)==1 else 1)
        print(f'{task:<28}{float(row_rate):>12.0%}{float(col_rate):>15.0%}')
    # Count errors out of 48 rather than rounding probabilities.
    x, y = binary_errors(row), binary_errors(col)
    assert len(x) == 65534 and all(u < 2*v for u,v in zip(x,y))
    print('The row reader also wins on every yes-or-no question whose answer')
    print(f'varies from grid to grid. The program checked all {len(x):,} questions.')


if __name__ == '__main__':
    main()
