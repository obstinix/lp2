"""N-Queens by backtracking. Sets of occupied lines make each safety check O(1)."""

import argparse


def solutions(n):
    """Yields every solution as a list with the queen's column for each row."""
    columns, rising, falling, placed = set(), set(), set(), []

    def place(row):
        if row == n:
            yield placed.copy()
            return
        for column in range(n):
            if column in columns or row + column in rising or row - column in falling:
                continue
            columns.add(column), rising.add(row + column), falling.add(row - column), placed.append(column)
            yield from place(row + 1)
            columns.remove(column), rising.remove(row + column), falling.remove(row - column), placed.pop()

    yield from place(0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", type=int, nargs="?", default=6)
    size = parser.parse_args().n
    if not 1 <= size <= 10:
        parser.error("n must be between 1 and 10")
    found = list(solutions(size))
    print(f"{len(found)} solutions for {size} queens")
    for queen in found[0] if found else []:
        print(" ".join("Q" if column == queen else "." for column in range(size)))
