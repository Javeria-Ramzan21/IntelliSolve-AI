"""The "Compare Algorithms" page: all four algorithms on the same puzzles."""

import csv
import io

import plotly.graph_objects as go
import streamlit as st

from core.constraints import EMPTY
from core.metrics import SolveStatus
from core.validator import validate_puzzle
from data.puzzles import PUZZLES, Puzzle
from evaluation.benchmark import (
    ALGORITHM_NAMES, LOGIC_NAME, format_value, run_benchmark,
)
from evaluation.summary import explain_results
from ui.styles import GREY, NAVY, TEAL
from ui.sudoku_grid import current_grid

OWN_PUZZLE = "My puzzle from the Solve page"
ALL_PUZZLES = "All sample puzzles"
RUN_CHOICES = (1, 3, 5)
STUCK = "Stuck (not solved)"


def _puzzle_label(choice):
    if choice in (OWN_PUZZLE, ALL_PUZZLES):
        return choice
    return f"{choice.name} ({choice.difficulty})"


def _get_own_puzzle():
    """Return the grid from the solver page, or None after explaining why not."""
    grid = current_grid()
    if all(value == EMPTY for row in grid for value in row):
        st.info("Your grid is empty. Enter a puzzle on the Solve a Puzzle page first.")
        return None
    errors = validate_puzzle(grid).errors
    if errors:
        st.error("**Fix your puzzle before comparing:**\n\n"
                 + "\n".join(f"- {error}" for error in errors))
        return None
    rows = tuple("".join(str(value) for value in row) for row in grid)
    return Puzzle("My puzzle", "Not classified", rows)


def table_rows(rows):
    """Turn BenchmarkRows into the text shown in the comparison table."""
    table = []
    for row in rows:
        stuck = row.algorithm == LOGIC_NAME and not row.solved
        stopped_early = stuck or row.status == SolveStatus.LIMIT_REACHED.value
        time_text = f"{row.median_seconds * 1000:,.2f} ms"
        table.append({
            "Algorithm": row.algorithm,
            "Result": STUCK if stuck else row.status,
            "Median time": time_text + (" (stopped early)" if stopped_early else ""),
            "Nodes explored": format_value(row.nodes),
            "Backtracks": format_value(row.backtracks),
            "Logical deductions": format_value(row.deductions),
        })
    return table


def named_table_rows(rows):
    """Return the table rows with the puzzle's name and difficulty in front."""
    return [
        {"Puzzle": row.puzzle, "Difficulty": row.difficulty, **cells}
        for row, cells in zip(rows, table_rows(rows))
    ]


def table_csv(rows):
    """Return the comparison table as CSV text, with the puzzle on each line."""
    table = named_table_rows(rows)
    text = io.StringIO(newline="")
    writer = csv.DictWriter(text, fieldnames=list(table[0]))
    writer.writeheader()
    writer.writerows(table)
    return text.getvalue()


def success_rows(rows):
    """Count how many puzzles each algorithm solved."""
    table = []
    for name in ALGORITHM_NAMES:
        results = [row.solved for row in rows if row.algorithm == name]
        table.append({
            "Algorithm": name,
            "Puzzles solved": f"{sum(results)} of {len(results)}",
        })
    return table


def bar_chart(names, values, labels, axis_title):
    """Return a horizontal bar chart with the exact value beside each bar."""
    figure = go.Figure(go.Bar(
        x=values, y=names, text=labels, orientation="h", width=0.5,
        textposition="outside", cliponaxis=False, marker_color=TEAL,
        textfont_color=NAVY, hovertemplate="%{y}: %{text}<extra></extra>",
    ))
    figure.update_layout(
        height=70 + 48 * len(names), bargap=0.4, plot_bgcolor="white",
        margin={"l": 0, "r": 70, "t": 10, "b": 40}, font_color=NAVY,
    )
    figure.update_xaxes(title=axis_title, rangemode="tozero", gridcolor=GREY, nticks=5)
    figure.update_yaxes(autorange="reversed", ticksuffix="  ")  # First row on top
    return figure


def _show_charts(rows):
    """Compare only the algorithms that solved the puzzle."""
    solved = [row for row in rows if row.solved]
    searches = [row for row in solved if row.nodes is not None]
    if not searches:
        return

    node_column, time_column = st.columns(2, gap="large")
    with node_column:
        st.subheader("Nodes explored")
        st.plotly_chart(bar_chart(
            [row.algorithm for row in searches], [row.nodes for row in searches],
            [f"{row.nodes:,}" for row in searches], "Nodes (fewer is better)",
        ), key="node_chart", config={"displayModeBar": False})
        st.caption("Search algorithms only. The Logic Engine does not explore nodes.")
    with time_column:
        st.subheader("Median time")
        times = [row.median_seconds * 1000 for row in solved]
        st.plotly_chart(bar_chart(
            [row.algorithm for row in solved], times,
            [f"{time:,.2f} ms" for time in times], "Milliseconds (lower is better)",
        ), key="time_chart", config={"displayModeBar": False})
        if len(solved) < len(rows):
            missing = ", ".join(row.algorithm for row in rows if not row.solved)
            st.caption(f"Not shown because it did not solve the puzzle: {missing}.")


def _show_table(table, rows):
    """Draw the table of measurements and the button that downloads it."""
    st.dataframe(table, hide_index=True, width="stretch")
    st.caption("N/A means that the measurement does not apply to that algorithm.")
    st.download_button("Download table (CSV)", table_csv(rows).encode("utf-8-sig"),
                       "comparison.csv", "text/csv", key="download_csv",
                       on_click="ignore")  # utf-8-sig helps Excel read the file


def _show_all_results(rows, repeats):
    """Show several puzzles: how many were solved, then every measurement."""
    st.subheader("Puzzles solved")
    st.dataframe(success_rows(rows), hide_index=True, width="stretch")
    st.subheader("All measurements")
    _show_table(named_table_rows(rows), rows)
    runs = "a single run" if repeats == 1 else f"the median of {repeats} runs"
    st.caption(
        f"Each time is {runs} on this computer. The Logic Engine never guesses, so "
        "getting stuck does not mean that a puzzle has no solution. A few puzzles "
        "cannot show which algorithm is best in general."
    )


def _show_results(rows, repeats):
    """Show one puzzle: the table, the charts and a summary in words."""
    _show_table(table_rows(rows), rows)
    _show_charts(rows)

    st.subheader("What these results show")
    st.write("\n".join(f"- {sentence}" for sentence in explain_results(rows)))
    runs = "a single run" if repeats == 1 else f"the median of {repeats} runs"
    st.caption(
        f"Each time is {runs} on this computer. Small differences can change from "
        "run to run, and one puzzle cannot show which algorithm is best in general."
    )


def show():
    """Draw the page."""
    st.title("Compare Algorithms")
    st.write("Run all four algorithms on the same puzzles and compare how they work.")

    puzzle_column, runs_column = st.columns([3, 1])
    choice = puzzle_column.selectbox(
        "Puzzle", [*PUZZLES, OWN_PUZZLE, ALL_PUZZLES], format_func=_puzzle_label, key="compare_puzzle"
    )
    repeats = runs_column.selectbox(
        "Runs per algorithm", RUN_CHOICES, index=1, key="compare_runs"
    )

    if choice == ALL_PUZZLES:
        puzzles = PUZZLES
    else:
        puzzle = _get_own_puzzle() if choice == OWN_PUZZLE else choice
        if puzzle is None:
            return
        puzzles = (puzzle,)

    if st.button("Run comparison", key="compare", type="primary"):
        with st.spinner("Running all four algorithms. Hard puzzles can take a while..."):
            rows = run_benchmark(puzzles, repeats=repeats)
        st.session_state["comparison"] = (puzzles, repeats, rows)

    saved = st.session_state.get("comparison")
    # Never show results next to a different puzzle or number of runs.
    if saved and saved[:2] == (puzzles, repeats):
        show_rows = _show_results if len(puzzles) == 1 else _show_all_results
        show_rows(saved[2], repeats)
    elif len(puzzles) > 1:
        st.info("Press Run comparison to measure every puzzle. This takes much "
                "longer than one puzzle, so start with 1 run.")
    else:
        st.info("Press Run comparison to measure the algorithms on this puzzle.")
