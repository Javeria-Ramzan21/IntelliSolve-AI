"""Describes benchmark results in plain English.

Every sentence is built from the measured rows, so it can only say what was
actually observed for one puzzle.
"""

from algorithms import backtracking, mrv_solver
from core.metrics import SolveStatus
from evaluation.benchmark import LOGIC_NAME


def _milliseconds(row):
    return f"{row.median_seconds * 1000:,.2f} ms"


def _compare_mrv_with_baseline(basic, mrv):
    """Say whether exploring fewer nodes also saved time."""
    counts = f"MRV explored {mrv.nodes:,} nodes and Basic Backtracking {basic.nodes:,}."
    if mrv.nodes >= basic.nodes:
        return counts
    if mrv.median_seconds < basic.median_seconds:
        return f"{counts} MRV was also faster."
    return (
        f"{counts} MRV was still not faster, because at each node it examines the "
        "empty cells and recalculates their candidates, stopping early only at a cell "
        "with none. Fewer nodes do not always mean less time."
    )


def explain_results(rows):
    """Return sentences about the BenchmarkRows of one puzzle."""
    by_name = {row.algorithm: row for row in rows}
    solved = [row for row in rows if row.solved]
    sentences = []

    if solved:
        fastest = min(solved, key=lambda row: row.median_seconds)
        sentences.append(
            f"{fastest.algorithm} had the lowest median time ({_milliseconds(fastest)}) "
            f"of the {len(solved)} algorithms that solved this puzzle."
        )
    if any(row.status == SolveStatus.UNSOLVABLE.value for row in rows):
        sentences.append("Search tried every possibility: this puzzle has no solution.")
    for row in rows:
        if row.status == SolveStatus.LIMIT_REACHED.value:
            sentences.append(
                f"{row.algorithm} ran out of time, so its result is unknown."
            )

    basic, mrv = by_name[backtracking.NAME], by_name[mrv_solver.NAME]
    if basic.solved and mrv.solved:
        sentences.append(_compare_mrv_with_baseline(basic, mrv))

    logic = by_name[LOGIC_NAME]
    if logic.solved:
        sentences.append(
            f"The Logic Engine solved it with {logic.deductions} deductions and "
            "no guessing."
        )
    else:
        sentences.append(
            f"The Logic Engine got stuck after {logic.deductions} deductions, so its "
            "time is not a solving time. Being stuck does not prove that a puzzle "
            "has no solution."
        )
    return sentences
