"""A* search for the cheapest path in a weighted directed graph."""

import heapq


def astar(graph, estimate, start, goal):
    """Returns (cost, path), or None if the goal cannot be reached.

    `estimate` must never exceed the real remaining cost, otherwise the path may not be the cheapest.
    """
    cost = {start: 0}
    parent = {start: None}
    waiting = [(estimate[start], start)]
    while waiting:
        total, node = heapq.heappop(waiting)
        if total > cost[node] + estimate[node]:
            continue  # a cheaper way to this node was found after it was queued
        if node == goal:
            path = []
            while node is not None:
                path.append(node)
                node = parent[node]
            return cost[goal], path[::-1]
        for neighbour, weight in graph[node]:
            new_cost = cost[node] + weight
            if new_cost < cost.get(neighbour, float("inf")):
                cost[neighbour] = new_cost
                parent[neighbour] = node
                heapq.heappush(waiting, (new_cost + estimate[neighbour], neighbour))
    return None


if __name__ == "__main__":
    example = {"A": [("B", 1), ("C", 5)], "B": [("C", 1), ("D", 7)], "C": [("D", 2)], "D": []}
    cost, path = astar(example, {"A": 3, "B": 3, "C": 2, "D": 0}, "A", "D")
    print(f"Cheapest path: {' -> '.join(path)} (cost {cost})")
