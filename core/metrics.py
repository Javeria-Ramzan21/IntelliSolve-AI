"""Shared measurements, so that every solver is judged in the same way.

Node:      one search state entered (one call of the recursive function).
Backtrack: one assignment undone because it led to a dead end.
"""

import time
from dataclasses import dataclass
from enum import Enum


class SolveStatus(Enum):
    """The three ways a search can end."""

    SOLVED = "Solved"
    UNSOLVABLE = "Unsolvable"        # Every possibility was tried
    LIMIT_REACHED = "Limit reached"  # Stopped early, so the answer is unknown


class SearchLimitReached(Exception):
    """Raised to stop a search that has used all of its allowed time."""


@dataclass
class SearchMetrics:
    """Counts the work done by one search and times it.

    Use it in a "with" block. The clock stops at the end, even after an error:

        metrics = SearchMetrics()
        with metrics:
            ...  # run the search

    time_limit is the most seconds allowed. None means no limit.
    """

    nodes: int = 0
    backtracks: int = 0
    elapsed_seconds: float = 0.0
    time_limit: float | None = None

    def __enter__(self):
        self._started_at = time.perf_counter()
        return self

    def __exit__(self, *error_details):
        self.elapsed_seconds = time.perf_counter() - self._started_at

    def enter_node(self):
        """Count one search state, or stop the search if time has run out.

        Every solver calls this once at the start of its recursive function.
        """
        if self.time_limit is not None:
            if time.perf_counter() - self._started_at >= self.time_limit:
                raise SearchLimitReached
        self.nodes += 1


@dataclass
class SolveResult:
    """What every solver returns."""

    algorithm: str
    status: SolveStatus
    metrics: SearchMetrics
    solution: list | None = None  # Stays None unless the puzzle was solved
