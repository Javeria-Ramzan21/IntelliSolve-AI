"""Tests for the comparison page and the sentences that describe its results."""

import csv
import io
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from algorithms import forward_checking
from core.metrics import SolveStatus
from data.puzzles import PUZZLES
from evaluation.benchmark import ALGORITHM_NAMES, LOGIC_NAME, BenchmarkRow, run_benchmark
from evaluation.summary import explain_results
from ui.comparison import (
    ALL_PUZZLES, OWN_PUZZLE, STUCK, bar_chart, table_csv, table_rows,
)

APP = str(Path(__file__).resolve().parent.parent / "app.py")
EASY, HARD = PUZZLES[1], PUZZLES[4]


@pytest.fixture
def app():
    """The app, open on the comparison page and set to one run each."""
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.radio(key="page").set_value("Compare Algorithms").run()
    return app.selectbox(key="compare_runs").set_value(1).run()


def compare(app, choice):
    app.selectbox(key="compare_puzzle").select(choice).run()
    return app.button(key="compare").click().run()


def read_table(app):
    """Return {algorithm: {column: text}} from the table on screen."""
    table = app.dataframe[0].value
    return {row["Algorithm"]: row for row in table.to_dict("records")}


# --- Page ---

def test_page_opens_from_the_home_page():
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.button(key="open_compare").click().run()
    assert not app.exception
    assert app.main.title[0].value == "Compare Algorithms"


def test_all_four_algorithms_solve_an_easy_puzzle(app):
    compare(app, EASY)
    assert not app.exception
    table = read_table(app)
    assert tuple(table) == ALGORITHM_NAMES
    assert all(row["Result"] == "Solved" for row in table.values())
    assert all(row["Median time"].endswith(" ms") for row in table.values())


def test_stuck_logic_engine_is_not_shown_as_solved_or_unsolvable(app):
    compare(app, HARD)
    table = read_table(app)
    assert table[LOGIC_NAME]["Result"] == STUCK
    assert table[LOGIC_NAME]["Median time"].endswith("(stopped early)")
    assert table[forward_checking.NAME]["Result"] == "Solved"
    captions = " ".join(caption.value for caption in app.caption)
    assert f"did not solve the puzzle: {LOGIC_NAME}." in captions
    text = " ".join(item.value for item in app.markdown)
    assert "got stuck after 13 deductions" in text


def test_only_metrics_that_apply_are_shown(app):
    compare(app, EASY)
    table = read_table(app)
    logic = table.pop(LOGIC_NAME)
    assert (logic["Nodes explored"], logic["Backtracks"]) == ("N/A", "N/A")
    assert logic["Logical deductions"] == "49"
    for row in table.values():
        assert row["Logical deductions"] == "N/A"
    metrics = forward_checking.solve(EASY.grid).metrics
    assert table[forward_checking.NAME]["Nodes explored"] == f"{metrics.nodes:,}"
    assert table[forward_checking.NAME]["Backtracks"] == f"{metrics.backtracks:,}"


def test_results_disappear_when_another_puzzle_is_chosen(app):
    compare(app, EASY)
    app.selectbox(key="compare_puzzle").select(PUZZLES[0]).run()
    assert len(app.dataframe) == 0
    assert "Press Run comparison" in app.info[0].value


def open_with_own_puzzle(cells):
    """Type numbers on the solver page, then choose that puzzle to compare."""
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.radio(key="page").set_value("Solve a Puzzle").run()
    if cells is None:
        app.button(key="load").click().run()
    for (r, c), text in (cells or {}).items():
        app.text_input(key=f"cell_{r}_{c}").set_value(text)
    app.run()
    app.radio(key="page").set_value("Compare Algorithms").run()
    app.selectbox(key="compare_runs").set_value(1).run()
    return app.selectbox(key="compare_puzzle").select(OWN_PUZZLE).run()


def test_own_puzzle_can_be_compared():
    app = open_with_own_puzzle(None)  # The Wikipedia example, loaded by button
    app.button(key="compare").click().run()
    assert read_table(app)["Basic Backtracking"]["Nodes explored"] == "4,209"


def test_empty_or_invalid_own_puzzle_is_not_compared():
    app = open_with_own_puzzle({})
    assert "Your grid is empty" in app.info[0].value
    app = open_with_own_puzzle({(0, 0): "5", (0, 1): "5"})
    assert "appears 2 times in row 1" in app.error[0].value
    assert "compare" not in [button.key for button in app.button]


def test_unsolvable_own_puzzle_is_explained_without_charts():
    app = open_with_own_puzzle(None)
    app.radio(key="page").set_value("Solve a Puzzle").run()
    app.text_input(key="cell_0_2").set_value("1").run()  # The answer is 4
    app.radio(key="page").set_value("Compare Algorithms").run()
    app.selectbox(key="compare_puzzle").select(OWN_PUZZLE).run()
    app.selectbox(key="compare_runs").set_value(1).run()
    app.button(key="compare").click().run()

    assert not app.exception
    results = [row["Result"] for row in read_table(app).values()]
    assert results == ["Unsolvable"] * 3 + [STUCK]
    assert len(app.get("plotly_chart")) == 0
    assert "has no solution" in " ".join(item.value for item in app.markdown)


def test_all_sample_puzzles_can_be_compared(app):
    app.selectbox(key="compare_puzzle").select(ALL_PUZZLES).run()
    assert "every puzzle" in app.info[0].value
    app.button(key="compare").click().run()
    assert not app.exception

    solved, measurements = (item.value.to_dict("records") for item in app.dataframe)
    assert [tuple(row.values()) for row in solved] == [
        ("Basic Backtracking", "6 of 6"), ("MRV Backtracking", "6 of 6"),
        ("MRV + Forward Checking", "6 of 6"), (LOGIC_NAME, "4 of 6"),
    ]
    assert [(row["Puzzle"], row["Algorithm"]) for row in measurements] == [
        (puzzle.name, name) for puzzle in PUZZLES for name in ALGORITHM_NAMES
    ]
    stuck = {row["Puzzle"] for row in measurements if row["Result"] == STUCK}
    assert stuck == {puzzle.name for puzzle in PUZZLES if puzzle.difficulty == "Hard"}
    assert len(app.get("plotly_chart")) == 0

    # The results of all puzzles must not stay next to a single puzzle.
    app.selectbox(key="compare_puzzle").select(EASY).run()
    assert len(app.dataframe) == 0


# --- Download ---

def test_csv_contains_the_table_on_screen(app):
    compare(app, EASY)
    assert app.get("download_button")[0].proto.label == "Download table (CSV)"
    rows = app.session_state["comparison"][2]
    saved = list(csv.DictReader(io.StringIO(table_csv(rows))))
    assert all(row.pop("Puzzle") == EASY.name for row in saved)
    assert all(row.pop("Difficulty") == "Easy" for row in saved)
    assert saved == app.dataframe[0].value.to_dict("records")


def test_csv_keeps_large_numbers_in_one_column():
    rows = run_benchmark([PUZZLES[0]], repeats=1)  # 4,209 nodes contains a comma
    saved = list(csv.DictReader(io.StringIO(table_csv(rows))))
    assert saved[0]["Nodes explored"] == "4,209"


# --- Chart ---

def test_bar_chart_uses_the_given_values_and_starts_at_zero():
    figure = bar_chart(["A", "B"], [1, 200], ["1 ms", "200 ms"], "Milliseconds")
    (bars,) = figure.data
    assert (list(bars.y), list(bars.x), list(bars.text)) == (
        ["A", "B"], [1, 200], ["1 ms", "200 ms"])
    assert figure.layout.xaxis.rangemode == "tozero"


# --- Sentences ---

def make_rows(basic, mrv, checking, logic_solved=True, status="Solved"):
    """Build rows from (nodes, seconds) pairs, to control what is described."""
    rows = [
        BenchmarkRow("P", "Easy", name, status == "Solved", status, seconds, seconds,
                     seconds, 1, nodes=nodes, backtracks=0)
        for name, (nodes, seconds) in zip(ALGORITHM_NAMES, (basic, mrv, checking))
    ]
    rows.append(BenchmarkRow(
        "P", "Easy", LOGIC_NAME, logic_solved,
        "Solved" if logic_solved else "Incomplete", 0.0001, 0.0001, 0.0001, 1,
        deductions=7, solved_without_guessing=logic_solved,
    ))
    return rows


def test_stuck_logic_engine_is_never_called_fastest():
    rows = make_rows((100, 0.5), (50, 0.2), (40, 0.1), logic_solved=False)
    text = " ".join(explain_results(rows))
    assert "MRV + Forward Checking had the lowest median time (100.00 ms)" in text
    assert "of the 3 algorithms" in text
    assert "stuck after 7 deductions" in text
    assert "does not prove" in text


@pytest.mark.parametrize("mrv_seconds, expected", [
    (0.1, "MRV was also faster."),
    (0.9, "Fewer nodes do not always mean less time."),
])
def test_nodes_and_time_are_compared_as_measured(mrv_seconds, expected):
    rows = make_rows((100, 0.5), (50, mrv_seconds), (40, 0.05))
    assert expected in " ".join(explain_results(rows))


def test_mrv_is_not_praised_when_it_explores_as_many_nodes():
    text = " ".join(explain_results(make_rows((50, 0.5), (50, 0.1), (40, 0.05))))
    assert "MRV explored 50 nodes and Basic Backtracking 50." in text
    assert "also faster" not in text
    assert "Fewer nodes" not in text


def test_time_limit_and_no_solution_are_described():
    for status, expected in [(SolveStatus.LIMIT_REACHED, "result is unknown"),
                             (SolveStatus.UNSOLVABLE, "this puzzle has no solution")]:
        rows = make_rows((9, 1), (9, 1), (9, 1), False, status.value)
        text = " ".join(explain_results(rows))
        assert expected in text
        assert "lowest median time" not in text


def test_time_limit_is_marked_in_the_table():
    rows = table_rows(run_benchmark([EASY], repeats=1, time_limit=0))
    assert rows[0]["Result"] == "Limit reached"
    assert rows[0]["Median time"].endswith("(stopped early)")
