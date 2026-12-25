"""Graph colouring by backtracking."""


def color(matrix, colors):
    """Returns a colour from 1 to `colors` per vertex, with neighbours differing, or None."""
    chosen = []

    def extend():
        vertex = len(chosen)
        if vertex == len(matrix):
            return True
        for candidate in range(1, colors + 1):
            if all(not matrix[vertex][other] or chosen[other] != candidate for other in range(vertex)):
                chosen.append(candidate)
                if extend():
                    return True
                chosen.pop()
        return False

    return chosen if extend() else None


if __name__ == "__main__":
    example = [[0, 1, 1, 1], [1, 0, 1, 0], [1, 1, 0, 1], [1, 0, 1, 0]]
    for limit in (2, 3):
        print(f"{limit} colours:", color(example, limit) or "not possible")
