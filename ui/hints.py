"""The hint panel of the solver page.

The reasoning comes from get_hint() in the logic engine. This file only checks
that the hint can be trusted, and displays it.
"""

from enum import Enum

import streamlit as st

from algorithms.logic_engine import Hint, get_hint
from algorithms.solution_counter import count_solutions
from core.metrics import SearchLimitReached
from ui.styles import highlight_hint_cell
from ui.sudoku_grid import place_number

CHECK_TIME_LIMIT = 5.0  # Seconds allowed for checking the grid


class Solvability(Enum):
    """What a search found out about a grid."""

    SOLVABLE = "at least one solution exists"
    UNSOLVABLE = "no solution exists"
    UNKNOWN = "time ran out before the search could tell"


def check_solvability(puzzle):
    """Search for one solution and return a Solvability.

    UNKNOWN means that time ran out: the puzzle is neither confirmed solvable nor
    confirmed unsolvable.
    """
    try:
        found = count_solutions(puzzle, limit=1, time_limit=CHECK_TIME_LIMIT)
    except SearchLimitReached:
        return Solvability.UNKNOWN
    return Solvability.SOLVABLE if found else Solvability.UNSOLVABLE


def find_hint(puzzle):
    """Return a hint only if the grid is confirmed to have a solution.

    The logic engine assumes that every number on the grid is correct. A wrong
    number can break no visible rule and still lead to a wrong deduction.
    """
    hint = get_hint(puzzle)
    if hint.deduction is None:
        return hint  # There is no move to check, only a message

    solvability = check_solvability(puzzle)
    if solvability is Solvability.SOLVABLE:
        return hint
    if solvability is Solvability.UNSOLVABLE:
        return Hint(
            "This grid has no solution, so at least one number on it must be wrong. "
            "Correct it first, because any hint would be based on that mistake."
        )
    return Hint(
        "No hint is shown, because the app could not verify within "
        f"{CHECK_TIME_LIMIT:g} seconds that this puzzle has a solution. "
        "Press Hint to try again."
    )


def show_hint(puzzle, hint):
    """Display a hint for this puzzle, or say why there is none.

    The number is placed only if the user presses Apply hint.
    """
    if hint.deduction is None:
        st.info(hint.message)
        return

    move = hint.deduction
    highlight_hint_cell((move.row, move.col))
    st.success(hint.message)

    cell_column, value_column, rule_column = st.columns([2, 1, 2])
    cell_column.metric("Cell", f"Row {move.row + 1}, col {move.col + 1}")
    value_column.metric("Value", move.number)
    rule_column.metric("Rule", move.rule)
    st.button("Apply hint", key="apply_hint", on_click=place_number,
              args=(puzzle, move.row, move.col, move.number))

    candidates = ", ".join(str(number) for number in sorted(hint.candidates))
    st.write(f"**Candidates for this cell:** {candidates}")
    st.write("**Why this is valid**")
    st.write("\n".join(f"- {line}" for line in hint.explanation))
