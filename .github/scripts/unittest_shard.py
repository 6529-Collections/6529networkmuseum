#!/usr/bin/env python3
"""Run one slice of `python -m unittest discover -s tests -v`.

CI runs the suite as several slices in parallel jobs. Every slice discovers the whole
suite exactly as `unittest discover` does, then runs its own share and nothing else.

The shares are disjoint and together hold every discovered test: a test goes to one
share, chosen by a rule that depends only on the discovered tests. The tests of a class
that defines setUpClass (or whose module defines setUpModule) stay together, so no slice
builds that fixture twice. `--list` prints each share's size without running anything.
"""

from __future__ import annotations

import argparse
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE_SET_UP_CLASS = unittest.TestCase.setUpClass.__func__


def flatten(suite: unittest.TestSuite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flatten(item)
        else:
            yield item


def unit_key(index: int, test: unittest.TestCase):
    """Tests that share one fixture share a key; every other test is its own unit."""
    cls = type(test)
    module = sys.modules.get(cls.__module__)
    if module is not None and hasattr(module, "setUpModule"):
        return ("module", cls.__module__)
    if cls.setUpClass.__func__ is not BASE_SET_UP_CLASS:
        return ("class", cls.__module__, cls.__qualname__)
    return ("test", index)


def partition(tests: list[unittest.TestCase], shards: int) -> list[list[unittest.TestCase]]:
    units: dict[object, list[tuple[int, unittest.TestCase]]] = {}
    for index, test in enumerate(tests):
        units.setdefault(unit_key(index, test), []).append((index, test))
    # Largest units first, each to the share with the fewest tests so far.
    ordered = sorted(units.values(), key=lambda unit: (-len(unit), unit[0][0]))
    loads = [0] * shards
    shares: list[list[tuple[int, unittest.TestCase]]] = [[] for _ in range(shards)]
    for unit in ordered:
        target = min(range(shards), key=lambda shard: (loads[shard], shard))
        shares[target].extend(unit)
        loads[target] += len(unit)
    result = [[test for _, test in sorted(share, key=lambda pair: pair[0])] for share in shares]
    if sum(len(share) for share in result) != len(tests):
        raise SystemExit("the shares do not add up to the discovered tests")
    if {id(test) for share in result for test in share} != {id(test) for test in tests}:
        raise SystemExit("the shares do not hold exactly the discovered tests")
    return result


class ShardLoader(unittest.TestLoader):
    def __init__(self, shard: int, shards: int, list_only: bool) -> None:
        super().__init__()
        self.shard = shard
        self.shards = shards
        self.list_only = list_only

    def discover(self, start_dir, pattern="test*.py", top_level_dir=None):
        tests = list(flatten(super().discover(start_dir, pattern, top_level_dir)))
        shares = partition(tests, self.shards)
        sizes = ", ".join(str(len(share)) for share in shares)
        print(f"discovered {len(tests)} tests; shares of {self.shards}: {sizes}", flush=True)
        mine = shares[self.shard - 1]
        print(f"running share {self.shard} of {self.shards}: {len(mine)} tests", flush=True)
        if self.list_only:
            raise SystemExit(0)
        return unittest.TestSuite(mine)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--shard", type=int, required=True, help="the share to run, from 1")
    parser.add_argument("--shards", type=int, required=True, help="how many shares the suite is dealt into")
    parser.add_argument("--durations", type=int, default=20, help="how many of the slowest tests to report")
    parser.add_argument("--list", action="store_true", help="print the share sizes and stop")
    args = parser.parse_args()
    if not 1 <= args.shard <= args.shards:
        parser.error("--shard must be between 1 and --shards")
    os.chdir(ROOT)
    # `python -m unittest` puts the working directory first on the path; the tests import `scripts`.
    sys.path.insert(0, str(ROOT))
    unittest.main(
        module=None,
        argv=["python -m unittest", "discover", "-s", "tests", "-v", "--durations", str(args.durations)],
        testLoader=ShardLoader(args.shard, args.shards, args.list),
    )


if __name__ == "__main__":
    main()
