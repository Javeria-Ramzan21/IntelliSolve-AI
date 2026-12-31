"""Compares the three search solvers and the logic engine on the same puzzles.

Run it from the project folder:

    .venv/Scripts/python.exe -m evaluation.benchmark

Add --save to also write the results to docs/benchmark_results.md.

How it is kept fair:
- Every algorithm gets the same puzzles, on the same computer, in the same run.
- Each is timed several times and the MEDIAN is reported, so one slow run
  caused by another program does not distort the result.
- Repeats are done in rounds (every algorithm once, then all again), so a
  temporary slowdown does not hit only one algorithm.
- Only solving is timed. Validating the puzzle is left out for all of them.
- Every answer is checked. "Solved" never relies on the algorithm's own claim.

Nodes, backtracks and deductions are the same in every run. Times are not.
"""

import argparse
import platform
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from algorithms import backtracking, forward_checking, mrv_solver
from algorithms.common import DEFAULT_TIME_LIMIT
from algorithms.logic_engine import solve_with_logic
from core.metrics import SolveStatus
from core.validator import is_solved, preserves_givens
from data.puzzles import PUZZLES

LOGIC_NAME = "Logic Engine"
SEARCH_SOLVERS = (backtracking, mrv_solver, forward_checking)
ALGORITHM_NAMES = tuple(solver.NAME for solver in SEARCH_SOLVERS) + (LOGIC_NAME,)
NOT_APPLICABLE = "N/A"
RESULTS_FILE = Path(__file__).resolve().parent.parent / "docs" / "benchmark_results.md"


@dataclass
class BenchmarkRow:
    """One algorithm on one puzzle. None means the metric does not apply."""

    puzzle: str
    difficulty: str
    algorithm: str
    solved: bool
    status: str
    median_seconds: float
    fastest_seconds: float
    slowest_seconds: float
    runs: int
    nodes: int | None = None
    backtracks: int | None = None
    deductions: int | None = None
    solved_without_guessing: bool | None = None  # Logic engine only


def _run_search(solver, puzzle, time_limit):
    """Run one search solver once. Return (seconds, facts about the run)."""
    grid = puzzle.grid
    result = solver.solve(grid, time_limit)
    solved = (
        result.status is SolveStatus.SOLVED
        and is_solved(result.solution)
        and preserves_givens(grid, result.solution)
    )
    return result.metrics.elapsed_seconds, {
        "solved": solved,
        "status": result.status.value,
        "nodes": result.metrics.nodes,
        "backtracks": result.metrics.backtracks,
    }


def _run_logic(puzzle):
    """Run the logic engine once. Return (seconds, facts about the run)."""
    grid = puzzle.grid
    result = solve_with_logic(grid)
    solved = is_solved(result.grid) and preserves_givens(grid, result.grid)
    return result.elapsed_seconds, {
        "solved": solved,
        "status": "Solved" if solved else "Incomplete",
        "deductions": len(result.steps),
        "solved_without_guessing": solved,
    }


def run_benchmark(puzzles=PUZZLES, repeats=5, time_limit=DEFAULT_TIME_LIMIT):
    """Run all four algorithms on every puzzle and return BenchmarkRows."""
    if repeats < 1:
        raise ValueError("repeats must be at least 1.")

    rows = []
    for puzzle in puzzles:
        times = {name: [] for name in ALGORITHM_NAMES}
        facts = {}
        for _ in range(repeats):
            for solver in SEARCH_SOLVERS:
                seconds, facts[solver.NAME] = _run_search(solver, puzzle, time_limit)
                times[solver.NAME].append(seconds)
            seconds, facts[LOGIC_NAME] = _run_logic(puzzle)
            times[LOGIC_NAME].append(seconds)

        for name in ALGORITHM_NAMES:
            rows.append(BenchmarkRow(
                puzzle=puzzle.name,
                difficulty=puzzle.difficulty,
                algorithm=name,
                median_seconds=float(np.median(times[name])),
                fastest_seconds=min(times[name]),
                slowest_seconds=max(times[name]),
                runs=repeats,
                **facts[name],
            ))
    return rows


def format_value(value):
    """Format one table value."""
    if value is None:
        return NOT_APPLICABLE
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, int):
        return f"{value:,}"
    return str(value)


def format_table(rows):
    """Return the results as a Markdown table, which also reads well as text."""
    table = [[
        "Puzzle", "Difficulty", "Algorithm", "Solved", "Median ms", "Min-max ms",
        "Nodes", "Backtracks", "Deductions", "Solved without guessing",
    ]]
    for row in rows:
        table.append([
            row.puzzle, row.difficulty, row.algorithm, format_value(row.solved),
            f"{row.median_seconds * 1000:,.2f}",
            f"{row.fastest_seconds * 1000:,.2f}-{row.slowest_seconds * 1000:,.2f}",
            format_value(row.nodes), format_value(row.backtracks), format_value(row.deductions),
            format_value(row.solved_without_guessing),
        ])
    widths = [max(len(line[i]) for line in table) for i in range(len(table[0]))]
    table.insert(1, ["-" * width for width in widths])
    return "\n".join(
        "| " + " | ".join(text.ljust(w) for text, w in zip(line, widths)) + " |"
        for line in table
    )


def format_success_rates(rows):
    """Return one line per algorithm showing how many puzzles it solved."""
    lines = []
    for name in ALGORITHM_NAMES:
        results = [row.solved for row in rows if row.algorithm == name]
        lines.append(f"{name}: solved {sum(results)} of {len(results)}")
    return "\n".join(lines)


def build_report(rows, repeats):
    """Return the test conditions, the table and the success rates as text."""
    return (
        f"Python {platform.python_version()} on {platform.system()} "
        f"{platform.release()}, {platform.processor()}\n"
        f"Times are the median of {repeats} runs.\n\n"
        f"{format_table(rows)}\n\n{format_success_rates(rows)}\n"
    )


def _positive_int(text):
    """Read a whole number of at least 1, or let argparse explain the problem."""
    try:
        value = int(text)
    except ValueError:
        value = 0
    if value < 1:
        raise argparse.ArgumentTypeError(
            f"{text!r} is not a whole number of at least 1"
        )
    return value


def main():
    parser = argparse.ArgumentParser(description="Compare the Sudoku algorithms.")
    parser.add_argument("--repeats", type=_positive_int, default=5,
                        help="runs per algorithm")
    parser.add_argument("--save", action="store_true", help="also save the results")
    options = parser.parse_args()

    report = build_report(run_benchmark(repeats=options.repeats), options.repeats)
    print(report)
    if options.save:
        RESULTS_FILE.write_text(report, encoding="utf-8")
        print(f"Saved to {RESULTS_FILE}")


if __name__ == "__main__":
    main()
