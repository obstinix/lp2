import itertools
import os
import random

import pytest
from cryptography.fernet import Fernet

from ai.astar import astar
from ai.chatbot import UNKNOWN, reply
from ai.coloring import color
from ai.expert_system import RULES, SYMPTOMS, consult
from ai.nqueens import solutions
from ai.prim import spanning_tree
from ai.traversal import breadth_first, depth_first, undirected
from cloud.app_engine.main import app
from cloud.block_storage import BlockStorage, StorageError


def test_traversals():
    graph = undirected([("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")])
    assert breadth_first(graph, "A") == ["A", "B", "C", "D"]
    assert depth_first(graph, "A") == ["A", "B", "D", "C"]


def test_astar_improves_a_node_that_is_already_waiting():
    graph = {"A": [("B", 1), ("C", 5)], "B": [("C", 1)], "C": [("D", 1)], "D": []}
    assert astar(graph, dict.fromkeys(graph, 0), "A", "D") == (3, ["A", "B", "C", "D"])
    assert astar(graph, dict.fromkeys(graph, 0), "D", "A") is None


def cheapest(graph, start, goal):
    """All-pairs shortest paths as an independent reference."""
    far = float("inf")
    cost = {(a, b): 0 if a == b else far for a in graph for b in graph}
    for a, edges in graph.items():
        for b, weight in edges:
            cost[a, b] = min(cost[a, b], weight)
    for via, a, b in itertools.product(graph, repeat=3):
        cost[a, b] = min(cost[a, b], cost[a, via] + cost[via, b])
    return cost[start, goal]


def test_astar_matches_reference_on_random_graphs():
    rng = random.Random(1)
    for _ in range(200):
        graph = {a: [(b, rng.randint(1, 9)) for b in range(7) if a != b and rng.random() < 0.3] for a in range(7)}
        # Half the real distance is an estimate that never exceeds it.
        estimate = {node: min(cheapest(graph, node, 6) / 2, 1e6) for node in graph}
        found = astar(graph, estimate, 0, 6)
        assert (found[0] if found else float("inf")) == cheapest(graph, 0, 6)


def test_prim_matches_exhaustive_search():
    rng = random.Random(2)
    for _ in range(40):
        n = 5
        matrix = [[0] * n for _ in range(n)]
        for a, b in itertools.combinations(range(n), 2):
            matrix[a][b] = matrix[b][a] = rng.randint(1, 9)
        pairs = list(itertools.combinations(range(n), 2))
        best = min(
            sum(matrix[a][b] for a, b in tree)
            for tree in itertools.combinations(pairs, n - 1)
            if {v for edge in tree for v in edge} == set(range(n)) and len(breadth_first(undirected(tree), 0)) == n
        )
        assert sum(weight for *_, weight in spanning_tree(matrix)) == best


def test_prim_rejects_a_disconnected_graph():
    with pytest.raises(ValueError, match="not connected"):
        spanning_tree([[0, 1, 0], [1, 0, 0], [0, 0, 0]])


def test_coloring():
    triangle = [[0, 1, 1], [1, 0, 1], [1, 1, 0]]
    assert color(triangle, 2) is None
    assert sorted(color(triangle, 3)) == [1, 2, 3]


def test_nqueens_counts():
    assert [len(list(solutions(n))) for n in range(1, 9)] == [1, 0, 0, 2, 10, 4, 40, 92]


def test_chatbot():
    assert "9 AM" in reply("When do you OPEN?")
    assert "UPI" in reply("can i pay by card")
    assert reply("quantum physics") == UNKNOWN
    assert reply("") == UNKNOWN


def test_expert_system_matches_the_rules_for_every_combination():
    for values in itertools.product([True, False], repeat=len(SYMPTOMS)):
        truth = dict(zip(SYMPTOMS, values))
        by_question = {question: truth[symptom] for symptom, question in SYMPTOMS.items()}
        names, answers = consult(by_question.get)
        assert names == [name for name, needs in RULES.items() if all(truth[s] == v for s, v in needs.items())]
        assert all(answers[s] == truth[s] for s in answers)


@pytest.fixture
def storage(tmp_path):
    return BlockStorage(tmp_path / "store", Fernet.generate_key(), block_size=10)


@pytest.mark.parametrize("size", [0, 1, 10, 11, 260, 5000])
def test_storage_returns_the_same_bytes(storage, size):
    data = os.urandom(size)
    assert storage.put("file.bin", data) == -(-size // 10)
    assert storage.get("file.bin") == data


def test_storage_is_encrypted_and_cleans_up(storage):
    storage.put("a.txt", b"a secret message that spans several blocks")
    storage.put("b.txt", b"other")
    storage.put("a.txt", b"short")
    stored = [path.read_bytes() for path in storage.folder.iterdir() if path.name != "index.json"]
    assert len(stored) == 2
    assert not any(b"short" in block or b"other" in block for block in stored)
    assert storage.get("a.txt") == b"short" and storage.get("b.txt") == b"other"
    assert storage.list() == {"a.txt": (5, 1), "b.txt": (5, 1)}


def test_storage_reports_problems(storage):
    storage.put("a.txt", b"some text")
    with pytest.raises(StorageError, match="no file"):
        storage.get("missing")
    with pytest.raises(StorageError, match="key is wrong"):
        BlockStorage(storage.folder, Fernet.generate_key()).get("a.txt")
    block = storage.folder / storage._index()["a.txt"]["blocks"][0]
    block.write_bytes(block.read_bytes()[:-5] + b"AAAAA")
    with pytest.raises(StorageError, match="damaged"):
        storage.get("a.txt")
    block.unlink()
    with pytest.raises(StorageError, match="missing"):
        storage.get("a.txt")


def test_app_engine_page():
    response = app.test_client().get("/")
    assert response.status_code == 200 and b"App Engine" in response.data
