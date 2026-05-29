import json
from contextlib import contextmanager
from pathlib import Path
from typing import Any


@contextmanager
def json_report(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    fh = open(path, "w", encoding="utf8")
    try:
        yield fh
    finally:
        fh.close()


def dump_json(path: Path, payload: Any):
    with json_report(path) as fh:
        json.dump(payload, fh, default=str, indent=2)
