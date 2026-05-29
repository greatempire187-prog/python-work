import csv
import logging
import time
from contextlib import contextmanager
from typing import Iterator, Dict, Callable


logger = logging.getLogger(__name__)


@contextmanager
def open_csv(path, mode="r", encoding="utf8"):
    fh = None
    try:
        fh = open(path, mode, encoding=encoding, newline="")
        yield fh
    finally:
        if fh:
            fh.close()


def csv_rows(path: str) -> Iterator[Dict[str, str]]:
    """Generator that yields CSV rows as dicts, skipping empty/corrupt rows."""
    with open_csv(path) as fh:
        reader = csv.DictReader(fh)
        for i, row in enumerate(reader, start=1):
            if not any((v and str(v).strip()) for v in row.values()):
                logger.debug("Skipping empty row %s", i)
                continue
            yield row


def timeit(func: Callable):
    """Simple timing decorator to log function duration."""

    def wrapper(*args, **kwargs):
        start = time.time()
        try:
            return func(*args, **kwargs)
        finally:
            dur = time.time() - start
            logger.debug("%s took %.3fs", func.__name__, dur)

    wrapper.__name__ = func.__name__
    return wrapper


def chunked(iterator, size: int):
    """Yield lists of items from iterator in chunks (memory-efficient)."""
    buf = []
    for item in iterator:
        buf.append(item)
        if len(buf) >= size:
            yield buf
            buf = []
    if buf:
        yield buf
