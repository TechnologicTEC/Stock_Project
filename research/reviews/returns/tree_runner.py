"""
THE REVIEW OF THE RETURNS FIXES, STEP 4: the lab's own figure for every key and day, made again from one tree of the repository, to a file outside the data folder.

It is run by its path, with REVIEW_TREE naming the tree whose `research` package is to be used: this working copy, or the tree of a commit exported to a scratch
folder (the last commit before the fixes). It calls that tree's own `returns_b_every_key.of_key` for every key of that tree's universe table, as the lab's `save`
does, and writes the same columns. So the file it writes from the tree of before the fixes is what `returns_part_b_before.parquet` should hold, and from this tree
what `returns_part_b_after.parquet` should. No call is made; nothing in the data folder is written.

    RESEARCH_DATA_ROOT=<the data folder> REVIEW_TREE=<a tree's top> python research/reviews/returns/tree_runner.py <out.parquet>
"""
import os
import sys

sys.path.insert(0, os.environ["REVIEW_TREE"])            # before any import of `research`: the workers start from this file too

WORKERS = 4


def one(key: str) -> list[tuple]:
    from research.workstreams.phase_2.returns_b_every_key import of_key

    return of_key(key)


def offline() -> None:
    from research.workstreams.phase_2.market_caps_returns import _offline

    _offline()


def main(out: str) -> None:
    from concurrent.futures import ProcessPoolExecutor

    import pandas as pd

    import research
    from research.workstreams.phase_2.market_caps_deals import table_rows

    if os.path.exists(out):
        raise SystemExit(f"{out} is there already: it is not written over")
    keys = sorted({row["ticker"] for index in ("sp500", "sp400") for row in table_rows(index)})
    with ProcessPoolExecutor(WORKERS, initializer=offline) as pool:
        rows = [row for got in pool.map(one, keys, chunksize=10) for row in got]
    frame = pd.DataFrame(rows, columns=["key", "day", "returns", "momentum", "count"])
    frame.to_parquet(out, index=False)
    print(os.path.basename(out), len(frame), "key days,", frame["key"].nunique(), "keys of", len(keys), "| research from", os.path.dirname(os.path.dirname(research.__file__)))


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        main(sys.argv[1])
