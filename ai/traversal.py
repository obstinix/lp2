"""Breadth-first and depth-first traversal of an undirected graph."""

from collections import deque


def undirected(edges):
    graph = {}
    for a, b in edges:
        graph.setdefault(a, []).append(b)
        graph.setdefault(b, []).append(a)
    return graph


def breadth_first(graph, start):
    order, seen, queue = [], {start}, deque([start])
    while queue:
        node = queue.popleft()
        order.append(node)
        for neighbour in graph[node]:
            if neighbour not in seen:
                seen.add(neighbour)
                queue.append(neighbour)
    return order


def depth_first(graph, node, seen=None):
    seen = set() if seen is None else seen
    seen.add(node)
    order = [node]
    for neighbour in graph[node]:
        if neighbour not in seen:
            order += depth_first(graph, neighbour, seen)
    return order


if __name__ == "__main__":
    example = undirected([("A", "B"), ("A", "C"), ("B", "D"), ("C", "E"), ("D", "F")])
    print("Breadth first:", *breadth_first(example, "A"))
    print("Depth first:  ", *depth_first(example, "A"))
