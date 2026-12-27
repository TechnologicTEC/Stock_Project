"""
The lab's own copy of the S&P 500 and 400 lists.

WHY. The site keeps its two lists of today's members in step with the index.
The lab's sector rule (research.lab.profiles) uses the same lists for another
purpose: a past member with no profile of its own gets the sector most common
among the listed names with its SEC industry code. So a refresh of the site's
lists could move the sector of a company in 2016, and with it the score the
control table is made of. The lab therefore reads the lists its results were
made on, and nothing the site changes later reaches it.

WHERE THEY CAME FROM. The site's two list files as they were at commit
cbb3b65, last refreshed on 17 Nov 2026, before pull request 16 refreshed them
on 26 Dec 2026. Copied byte for byte: git gives each copy the id it gave the
site's file at that commit.

  index   file        names   git's id of the file
  sp500   sp500.txt     503   b2c62aa6dfc076cc9061323d123c7df3b2884efa
  sp400   sp400.txt     400   34f452811c0ef86aa7134306d8cfb436a21f4581

A CHANGED COPY IS REFUSED. Each file is held to SHA256, comments included. The
hash is of the text as git holds it: the line endings git writes on Windows
are not a change.

SECOND_CLASSES are the tickers the site's reader left out at that commit, one
of two share classes of one company (Alphabet, Fox, News Corp). They are copied
too, since they were part of what the lab was handed.

A test fails if anything under research/ but the records of past runs reads the
site's lists (research.lab.rule_scan.reads_the_sites_lists).
"""
from __future__ import annotations

import hashlib
from pathlib import Path

FOLDER = Path(__file__).resolve().parent / "stock_lists_17_nov_2026"
SHA256 = {"sp500": "80e53b6a24f94fd6a8f02645a25a0cd6f6f56d25ef2fbe0926f9e095f862c289",
          "sp400": "b3622678fd7ce25f49d9a65b4481168e2a8eaff6c9fd36b34af0ae1090d8196c"}
SECOND_CLASSES = ("FOX", "GOOG", "NWS")


class NotTheLabsLists(RuntimeError):
    """A list file is not the one the lab's results were made on. Nothing was handed over."""


def constituents(index: str) -> tuple[str, ...]:
    """Every ticker of the lab's list for an index, both share classes of a company included, in the file's order."""
    if index not in SHA256:
        raise ValueError(f"The lab has no list of {index!r}; it has {', '.join(SHA256)}.")
    path = FOLDER / f"{index}.txt"
    body = path.read_bytes().replace(b"\r\n", b"\n")
    found = hashlib.sha256(body).hexdigest()
    if found != SHA256[index]:
        raise NotTheLabsLists(f"{path.name} is not the list the lab's results were made on (its hash is {found[:12]}..., and it should be "
                              f"{SHA256[index][:12]}...). Nothing was handed over.")
    lines = (line.strip() for line in body.decode("utf-8").splitlines())
    return tuple(line.upper() for line in lines if line and not line.startswith("#"))


def tickers(index: str) -> tuple[str, ...]:
    """The lab's list for an index, one ticker a company (SECOND_CLASSES left out)."""
    return tuple(ticker for ticker in constituents(index) if ticker not in SECOND_CLASSES)
