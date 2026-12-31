"""The "Solve a Puzzle" page: choose or type a puzzle, check it, get a hint or solve it."""

import streamlit as st

from algorithms.logic_engine import solve_with_logic
from algorithms.solution_counter import count_solutions
from core.candidates import get_empty_cells
from core.constraints import EMPTY
from core.metrics import SearchLimitReached, SolveStatus
from core.validator import is_solved, preserves_givens, validate_puzzle
from data.puzzles import PUZZLES
from evaluation.benchmark import ALGORITHM_NAMES, LOGIC_NAME, SEARCH_SOLVERS
from ui.hints import find_hint, show_hint
from ui.puzzle_file import show_puzzle_file
from ui.styles import highlight_problem_cells
from ui.sudoku_grid import (
    candidates_html, clear_board, set_board, show_input_grid, solution_html,
)

TIME_LIMIT = 30.0            # Seconds allowed for solving
UNIQUENESS_TIME_LIMIT = 5.0  # Seconds allowed for the "only solution?" check

SOLVERS = {solver.NAME: solver for solver in SEARCH_SOLVERS}
DIFFICULTIES = ("Easy", "Medium", "Hard")


def _load_sample(sample):
    set_board(sample.grid)


def _show_puzzle_picker():
    """Let the user load a sample puzzle or clear the grid."""
    level_column, puzzle_column = st.columns([1, 2])
    level = level_column.selectbox("Difficulty", DIFFICULTIES, key="difficulty")
    sample = puzzle_column.selectbox(
        "Sample puzzle",
        [puzzle for puzzle in PUZZLES if puzzle.difficulty == level],
        format_func=lambda puzzle: puzzle.name,
        key="sample",
    )
    load_column, clear_column = st.columns(2)
    load_column.button("Load puzzle", key="load", width="stretch",
                       on_click=_load_sample, args=(sample,))
    clear_column.button("Clear grid", key="clear", width="stretch",
                        on_click=clear_board)


def _show_candidates(puzzle):
    """Offer a second grid that shows what each empty cell could contain."""
    if st.toggle("Show candidates", key="show_candidates"):
        st.html(candidates_html(puzzle))
        st.caption(
            "Small numbers are candidates: they are not yet in the same row, column "
            "or box. This is each empty cell's domain."
        )


def _has_other_solutions(puzzle):
    """Return True or False, or None if there was no time to find out."""
    try:
        return count_solutions(puzzle, time_limit=UNIQUENESS_TIME_LIMIT) > 1
    except SearchLimitReached:
        return None


def _solve(puzzle, algorithm):
    """Run the chosen algorithm and remember the outcome with its puzzle."""
    outcome = {"puzzle": puzzle, "algorithm": algorithm}
    if algorithm == LOGIC_NAME:
        outcome["result"] = solve_with_logic(puzzle)
    else:
        result = SOLVERS[algorithm].solve(puzzle, TIME_LIMIT)
        solved = result.status is SolveStatus.SOLVED
        outcome["result"] = result
        outcome["other_solutions"] = _has_other_solutions(puzzle) if solved else None
    st.session_state["outcome"] = outcome


def _show_search_metrics(metrics):
    """Show the measurements recorded by a search solver."""
    time_column, node_column, backtrack_column = st.columns(3)
    time_column.metric("Time", f"{metrics.elapsed_seconds * 1000:,.1f} ms")
    node_column.metric("Nodes explored", f"{metrics.nodes:,}")
    backtrack_column.metric("Backtracks", f"{metrics.backtracks:,}")


def _show_solution(puzzle, solution):
    """Draw a finished grid, after checking it instead of trusting the solver."""
    if not (is_solved(solution) and preserves_givens(puzzle, solution)):
        st.error("The solver returned a wrong answer. Please report this bug.")
        return
    st.html(solution_html(puzzle, solution))
    st.caption("Dark numbers were given. Teal numbers were found by the solver.")


def step_rows(steps):
    """Turn the logic engine's Deductions into the rows of a table."""
    return [
        {
            "Step": position,
            "Row": step.row + 1,
            "Column": step.col + 1,
            "Number": step.number,
            "Rule": step.rule,
            # Only a Hidden Single is found in one particular unit.
            "Found in": f"{step.unit.kind} {step.unit.number}" if step.unit else "cell",
        }
        for position, step in enumerate(steps, start=1)
    ]


def _show_logic_outcome(puzzle, result):
    """Explain how far the logic engine got.

    Stopping early only means that its two rules were not enough. It says
    nothing about whether the puzzle has a solution.
    """
    if result.is_complete:
        st.success(f"Solved with {LOGIC_NAME}, without guessing.")
    else:
        st.warning(
            "The Logic Engine could not finish this puzzle using Naked Singles and "
            "Hidden Singles. Try a search algorithm."
        )

    time_column, deduction_column = st.columns(2)
    time_column.metric("Time", f"{result.elapsed_seconds * 1000:,.1f} ms")
    deduction_column.metric("Logical deductions", len(result.steps))

    if result.is_complete:
        _show_solution(puzzle, result.grid)
    else:
        st.caption(
            f"It filled {len(result.steps)} of "
            f"{len(get_empty_cells(puzzle))} empty cells before it stopped."
        )
        # Off at first, so that an unfinished grid is not mistaken for an answer.
        if result.steps and st.toggle("Show the unfinished grid", key="show_partial"):
            st.html(solution_html(puzzle, result.grid))
            st.caption(
                "Not a solution. Teal numbers were deduced from the numbers in the "
                "puzzle. Blank cells were not solved."
            )

    if result.steps:
        with st.expander("Show every step in order"):
            st.dataframe(step_rows(result.steps), hide_index=True, width="stretch")


def _show_search_outcome(outcome):
    """Explain how a search ended: solved, unsolvable or out of time."""
    puzzle, result = outcome["puzzle"], outcome["result"]

    if result.status is SolveStatus.SOLVED:
        st.success(f"Solved with {result.algorithm}.")
        _show_search_metrics(result.metrics)
        _show_solution(puzzle, result.solution)
        if outcome["other_solutions"]:
            st.info("This puzzle has more than one solution. This is one of them.")
        elif outcome["other_solutions"] is None:  # Unknown is not the same as "no"
            st.info(
                f"The app could not check within {UNIQUENESS_TIME_LIMIT:g} seconds "
                "whether this is the only solution."
            )
        return

    if result.status is SolveStatus.UNSOLVABLE:
        st.error(
            "This puzzle has no solution. It breaks no visible rule, but "
            f"{result.algorithm} tried every possibility and none worked."
        )
    else:
        st.warning(
            f"{result.algorithm} stopped after {TIME_LIMIT:g} seconds without an "
            "answer. The puzzle may still have a solution. Try another algorithm."
        )
    _show_search_metrics(result.metrics)


def show():
    """Draw the page."""
    st.title("Solve a Puzzle")
    st.write("Load a sample or type your own puzzle. Leave unknown cells blank.")

    puzzle_side, result_side = st.columns(2, gap="large")

    with puzzle_side:
        st.subheader("Puzzle")
        _show_puzzle_picker()
        puzzle = show_input_grid()
        show_puzzle_file(puzzle)

    validation = validate_puzzle(puzzle)
    highlight_problem_cells(validation.problem_cells)
    if validation.is_valid:
        with puzzle_side:
            _show_candidates(puzzle)

    with result_side:
        st.subheader("Result")
        algorithm = st.selectbox("Algorithm", ALGORITHM_NAMES, key="algorithm")
        solve_column, hint_column = st.columns(2)
        solve_clicked = solve_column.button("Solve", key="solve", type="primary",
                                            width="stretch")
        hint_clicked = hint_column.button("Hint", key="hint", width="stretch")

        if not validation.is_valid:
            st.error("**Fix the puzzle before solving:**\n\n"
                     + "\n".join(f"- {error}" for error in validation.errors))
            return

        if solve_clicked:
            with st.spinner(f"Solving with {algorithm}..."):
                _solve(puzzle, algorithm)
            st.session_state.pop("last_hint", None)  # Show only the newest result
        elif hint_clicked:
            st.session_state["last_hint"] = (puzzle, find_hint(puzzle))
            st.session_state.pop("outcome", None)

        outcome = st.session_state.get("outcome")
        last_hint = st.session_state.get("last_hint")
        # Old results must not be shown next to a puzzle that has changed.
        if last_hint and last_hint[0] == puzzle:
            show_hint(*last_hint)
        elif outcome and outcome["puzzle"] == puzzle:
            if outcome["algorithm"] == LOGIC_NAME:
                _show_logic_outcome(puzzle, outcome["result"])
            else:
                _show_search_outcome(outcome)
        elif all(value == EMPTY for row in puzzle for value in row):
            st.info("The grid is empty. Load a sample puzzle to begin.")
        else:
            st.info("No rule is broken. Press Hint for one step, or choose an "
                    "algorithm and press Solve.")
