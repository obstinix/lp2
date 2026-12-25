"""Stores files as encrypted blocks in a folder, in the way distributed file systems split large files.

Everything stays on one disk: there is no network, replication or access control.
"""

import argparse
import hashlib
import json
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken

BLOCK_SIZE = 64 * 1024


class StorageError(Exception):
    pass


class BlockStorage:
    def __init__(self, folder, key, block_size=BLOCK_SIZE):
        self.folder = Path(folder)
        self.cipher = Fernet(key)
        self.block_size = block_size

    def _index(self):
        path = self.folder / "index.json"
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    def _save(self, index):
        self.folder.mkdir(parents=True, exist_ok=True)
        temporary = self.folder / "index.tmp"
        temporary.write_text(json.dumps(index, indent=2), encoding="utf-8")
        temporary.replace(self.folder / "index.json")

    def put(self, name, data):
        """Stores the data and returns the number of blocks. An existing file of that name is replaced."""
        self.folder.mkdir(parents=True, exist_ok=True)
        blocks = []
        for start in range(0, len(data), self.block_size):
            token = self.cipher.encrypt(data[start : start + self.block_size])
            block = hashlib.sha256(token).hexdigest()
            (self.folder / block).write_bytes(token)
            blocks.append(block)
        index = self._index()
        replaced = index.get(name, {"blocks": []})["blocks"]
        index[name] = {"size": len(data), "blocks": blocks}
        self._save(index)
        for block in replaced:
            (self.folder / block).unlink(missing_ok=True)
        return len(blocks)

    def get(self, name):
        entry = self._index().get(name)
        if entry is None:
            raise StorageError(f"There is no file called '{name}'")
        try:
            return b"".join(self.cipher.decrypt((self.folder / block).read_bytes()) for block in entry["blocks"])
        except FileNotFoundError:
            raise StorageError(f"A block of '{name}' is missing") from None
        except InvalidToken:
            raise StorageError(f"A block of '{name}' is damaged, or the key is wrong") from None

    def list(self):
        return {name: (entry["size"], len(entry["blocks"])) for name, entry in self._index().items()}


def load_key(path):
    path = Path(path)
    if not path.exists():
        path.write_bytes(Fernet.generate_key())
        print(f"Created a new key in {path}. Files cannot be read without it.")
    return path.read_bytes()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store", default="store")
    parser.add_argument("--key", default="storage.key")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("put").add_argument("file", type=Path)
    get = commands.add_parser("get")
    get.add_argument("name")
    get.add_argument("output", type=Path)
    commands.add_parser("list")
    args = parser.parse_args()

    try:
        storage = BlockStorage(args.store, load_key(args.key))
        if args.command == "put":
            print(f"Stored {args.file.name} in {storage.put(args.file.name, args.file.read_bytes())} blocks")
        elif args.command == "get":
            args.output.write_bytes(storage.get(args.name))
            print(f"Wrote {args.output}")
        else:
            for name, (size, blocks) in storage.list().items():
                print(f"{name}: {size} bytes in {blocks} blocks")
    except (StorageError, OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
