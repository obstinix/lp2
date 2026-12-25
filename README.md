# lp2

Classic AI algorithms and a small encrypted block store, written as short Python modules with tests.

![Terminal session running the examples and storing a file](assets/demo.gif)

| Module | What it does |
|---|---|
| [`ai/traversal.py`](ai/traversal.py) | Breadth-first and depth-first traversal |
| [`ai/astar.py`](ai/astar.py) | Cheapest path with A* |
| [`ai/prim.py`](ai/prim.py) | Minimum spanning tree with Prim's algorithm |
| [`ai/coloring.py`](ai/coloring.py) | Graph colouring by backtracking |
| [`ai/nqueens.py`](ai/nqueens.py) | Every solution to the N-Queens puzzle |
| [`ai/chatbot.py`](ai/chatbot.py) | Keyword-matching support chatbot for a made-up shop |
| [`ai/expert_system.py`](ai/expert_system.py) | Rule-based questions about common symptoms |
| [`cloud/block_storage.py`](cloud/block_storage.py) | Splits files into encrypted blocks and puts them back together |
| [`cloud/app_engine/`](cloud/app_engine) | Minimal Flask app with a Google App Engine configuration |

## Run

Needs Python 3.10 or later. The `ai` modules use only the standard library.

```bash
pip install -r requirements.txt
python -m ai.astar
python -m ai.nqueens 8
python -m cloud.block_storage put README.md
python -m cloud.block_storage list
python -m cloud.block_storage get README.md copy.md
python -m pytest
```

```text
$ python -m ai.astar
Cheapest path: A -> B -> C -> D (cost 4)
```

## Block storage

```mermaid
flowchart LR
    F[File] --> S[Split into 64 KB blocks] --> E[Encrypt and sign each block] --> D[(store/)]
    E --> I[index.json<br/>name, size, block order]
    I --> R[Read blocks in order]
    D --> R --> V[Verify and decrypt] --> O[Original file]
```

Blocks are encrypted with Fernet (AES-128-CBC with HMAC-SHA256), so a damaged block or a wrong key is reported instead of returning wrong data. The key is created in `storage.key` on first use. Without it, the files cannot be recovered.

## Limitations

- The block store lives in one local folder. It has no network, replication or access control, and file names in the index are not encrypted.
- The chatbot matches words. It has no language model.
- The expert system is a programming example with five simplified rules. It is not medical advice.
- The App Engine app was tested locally, not deployed.
