"""Prim's greedy algorithm for a minimum spanning tree."""


def spanning_tree(matrix, start=0):
    """Returns the chosen edges as (from, to, weight). A 0 in the matrix means there is no edge."""
    inside = {start}
    edges = []
    while len(inside) < len(matrix):
        candidates = [
            (matrix[a][b], a, b) for a in inside for b in range(len(matrix)) if b not in inside and matrix[a][b]
        ]
        if not candidates:
            raise ValueError("The graph is not connected, so it has no spanning tree")
        weight, a, b = min(candidates)
        inside.add(b)
        edges.append((a, b, weight))
    return edges


if __name__ == "__main__":
    example = [[0, 2, 0, 6, 0], [2, 0, 3, 8, 5], [0, 3, 0, 0, 7], [6, 8, 0, 0, 9], [0, 5, 7, 9, 0]]
    tree = spanning_tree(example)
    for a, b, weight in tree:
        print(f"{a} - {b}: {weight}")
    print("Total weight:", sum(weight for *_, weight in tree))
