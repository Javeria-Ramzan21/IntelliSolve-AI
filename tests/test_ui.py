"""Tests that use the real app through Streamlit's AppTest tool.

AppTest runs app.py without a browser. It can click buttons, type in boxes and
read messages, but it cannot check colours or layout.
"""

import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from algorithms.logic_engine import get_hint, solve_with_logic
from core.candidates import get_candidates
from core.constraints import find_conflicts
from core.validator import is_solved, validate_puzzle
from data.puzzles import PUZZLES
from ui import hints, solver_page
from ui.styles import LIGHT_AMBER, TEAL
from ui.sudoku_grid import candidates_html, solution_html, text_to_value

APP = str(Path(__file__).resolve().parent.parent / "app.py")
EXAMPLE = PUZZLES[0]


@pytest.fixture
def app():
    """The app, open on the solver page with an empty grid."""
    app = AppTest.from_file(APP, default_timeout=60).run()
    return app.radio(key="page").set_value("Solve a Puzzle").run()


@pytest.fixture
def loaded(app):
    """The solver page after loading the Wikipedia example."""
    return click(app, "load")


def click(app, key):
    return app.button(key=key).click().run()


def type_in(app, row, col, text):
    return app.text_input(key=f"cell_{row}_{col}").set_value(text).run()


def read_boxes(app):
    return [[app.text_input(key=f"cell_{r}_{c}").value for c in range(9)]
            for r in range(9)]


def as_boxes(grid):
    return [[str(value) if value else "" for value in row] for row in grid]


def shown_solutions(app):
    return [h.proto.body for h in app.get("html") if "<table" in h.proto.body]


# --- Dashboard and navigation ---

def test_home_page_opens_first():
    app = AppTest.from_file(APP, default_timeout=60).run()
    assert not app.exception
    assert "IntelliSolve" in [title.value for title in app.title]
    text = " ".join(item.value for item in app.markdown)
    for name in ("Javeria Ramzan", "Malaika Ramzan", "Meer Haseeb"):
        assert name in text


def test_start_solving_opens_the_solver():
    app = click(AppTest.from_file(APP, default_timeout=60).run(), "start")
    assert not app.exception
    assert app.main.title[0].value == "Solve a Puzzle"
    assert app.radio(key="page").value == "Solve a Puzzle"


def test_puzzle_survives_visiting_another_page(loaded):
    type_in(loaded, 0, 2, "4")
    before = read_boxes(loaded)
    loaded.radio(key="page").set_value("Home").run()
    loaded.radio(key="page").set_value("Solve a Puzzle").run()
    assert read_boxes(loaded) == before


# --- Input ---

@pytest.mark.parametrize("text, value", [
    ("", 0), (" ", 0), ("0", 0), ("1", 1), ("9", 9), ("x", "x"), ("²", "²"),
])
def test_text_to_value(text, value):
    assert text_to_value(text) == value


def test_grid_starts_empty(app):
    assert not app.exception
    assert read_boxes(app) == [[""] * 9] * 9
    assert "grid is empty" in app.info[0].value


@pytest.mark.parametrize("sample", PUZZLES, ids=lambda p: p.name)
def test_every_sample_can_be_loaded(app, sample):
    app.selectbox(key="difficulty").set_value(sample.difficulty).run()
    app.selectbox(key="sample").select(sample).run()
    click(app, "load")
    assert read_boxes(app) == as_boxes(sample.grid)


def test_clear_empties_the_grid(loaded):
    click(loaded, "clear")
    assert read_boxes(loaded) == [[""] * 9] * 9


def typed_cells_css(app):
    """Return the CSS that marks typed numbers, or "" if there is none."""
    found = [h.proto.body for h in app.get("html")
             if h.proto.body.startswith("<style>.st-key") and f"color: {TEAL}" in h.proto.body]
    return "".join(found)


def test_typed_numbers_look_different_from_loaded_ones(loaded):
    assert typed_cells_css(loaded) == ""
    type_in(loaded, 0, 2, "4")   # Fills an empty cell
    type_in(loaded, 8, 8, "3")   # Replaces the loaded 9
    css = typed_cells_css(loaded)
    assert css.count("st-key-cell") == 2
    assert "cell_0_2" in css and "cell_8_8" in css
    type_in(loaded, 0, 2, "")
    type_in(loaded, 8, 8, "9")
    assert typed_cells_css(loaded) == ""


def test_typed_numbers_are_remembered_on_another_page(loaded):
    type_in(loaded, 0, 2, "4")
    loaded.radio(key="page").set_value("Home").run()
    loaded.radio(key="page").set_value("Solve a Puzzle").run()
    assert "cell_0_2" in typed_cells_css(loaded)


def test_puzzle_typed_from_the_start_has_only_given_numbers(app):
    type_in(app, 0, 0, "5")
    assert typed_cells_css(app) == ""


def test_loading_or_clearing_forgets_typed_numbers(loaded):
    type_in(loaded, 0, 2, "4")
    click(loaded, "load")
    assert typed_cells_css(loaded) == ""
    type_in(loaded, 0, 2, "4")
    click(loaded, "clear")
    assert typed_cells_css(loaded) == ""


# --- Validation ---

def test_duplicate_is_explained_and_not_solved(loaded):
    type_in(loaded, 0, 2, "5")
    click(loaded, "solve")
    assert "The number 5 appears 2 times in row 1" in loaded.error[0].value
    assert shown_solutions(loaded) == []


def test_letter_is_explained(app):
    type_in(app, 3, 6, "x")
    assert "Invalid value 'x' at row 4, column 7" in app.error[0].value


def test_correcting_a_mistake_removes_the_error(loaded):
    type_in(loaded, 0, 2, "5")
    type_in(loaded, 0, 2, "")
    assert len(loaded.error) == 0


# --- Solving ---

@pytest.mark.parametrize("algorithm", solver_page.SOLVERS)
def test_each_algorithm_solves_and_reports(loaded, solution, algorithm):
    loaded.selectbox(key="algorithm").set_value(algorithm).run()
    click(loaded, "solve")
    assert not loaded.exception
    assert loaded.success[0].value == f"Solved with {algorithm}."
    assert shown_solutions(loaded) == [solution_html(EXAMPLE.grid, solution)]
    assert read_boxes(loaded) == as_boxes(EXAMPLE.grid)  # The puzzle is kept

    metrics = {metric.label: metric.value for metric in loaded.metric}
    expected = solver_page.SOLVERS[algorithm].solve(EXAMPLE.grid).metrics
    assert metrics["Nodes explored"] == f"{expected.nodes:,}"
    assert metrics["Backtracks"] == f"{expected.backtracks:,}"
    assert metrics["Time"].endswith(" ms")


def solve_with_logic_engine(app, sample):
    """Load a sample puzzle and solve it with the Logic Engine."""
    app.selectbox(key="difficulty").set_value(sample.difficulty).run()
    app.selectbox(key="sample").select(sample).run()
    click(app, "load")
    app.selectbox(key="algorithm").set_value("Logic Engine").run()
    return click(app, "solve")


def test_all_four_algorithms_are_offered(app):
    assert app.selectbox(key="algorithm").options == [
        "Basic Backtracking", "MRV Backtracking", "MRV + Forward Checking",
        "Logic Engine",
    ]


def test_logic_engine_solves_an_easy_puzzle(app, solution):
    solve_with_logic_engine(app, EXAMPLE)
    assert not app.exception
    assert app.success[0].value == "Solved with Logic Engine, without guessing."
    assert shown_solutions(app) == [solution_html(EXAMPLE.grid, solution)]
    assert len(app.warning) == 0


@pytest.mark.parametrize("sample", PUZZLES[4:], ids=lambda p: p.name)
def test_logic_engine_getting_stuck_is_not_called_unsolvable(app, sample):
    solve_with_logic_engine(app, sample)
    assert not app.exception
    assert app.warning[0].value == (
        "The Logic Engine could not finish this puzzle using Naked Singles and "
        "Hidden Singles. Try a search algorithm."
    )
    assert len(app.error) == 0
    assert len(app.success) == 0
    assert shown_solutions(app) == []


@pytest.mark.parametrize("sample, deductions", [
    (PUZZLES[0], 51),  # Easy: every empty cell
    (PUZZLES[3], 53),  # Medium: every empty cell
    (PUZZLES[4], 13),  # Hard: stuck after 13
    (PUZZLES[5], 0),   # Hard: nothing to deduce
], ids=lambda value: getattr(value, "name", str(value)))
def test_logic_engine_shows_deductions_and_time(app, sample, deductions):
    solve_with_logic_engine(app, sample)
    metrics = {metric.label: metric.value for metric in app.metric}
    assert set(metrics) == {"Time", "Logical deductions"}
    assert metrics["Logical deductions"] == str(deductions)
    assert len(solve_with_logic(sample.grid).steps) == deductions
    assert metrics["Time"].endswith(" ms")


@pytest.mark.parametrize("sample", PUZZLES[3:5], ids=lambda p: p.name)
def test_logic_engine_lists_its_steps_in_order(app, sample):
    """Following the listed steps by hand must give the same grid."""
    solve_with_logic_engine(app, sample)
    result = solve_with_logic(sample.grid)
    rows = app.dataframe[0].value.to_dict("records")
    assert [row["Step"] for row in rows] == list(range(1, len(result.steps) + 1))
    assert [row["Rule"] for row in rows] == [step.rule for step in result.steps]
    for row in rows:
        assert (row["Found in"] == "cell") == (row["Rule"] == "Naked Single")

    grid = sample.grid
    for row in rows:  # For example "7 at row 2, col 6"
        number, r, c = (int(text) for text in re.findall(r"\d", row["Move"]))
        assert grid[r - 1][c - 1] == 0
        grid[r - 1][c - 1] = number
    assert grid == result.grid


def test_unfinished_grid_is_shown_only_on_request(app):
    sample = PUZZLES[4]
    solve_with_logic_engine(app, sample)
    assert shown_solutions(app) == []
    app.toggle(key="show_partial").set_value(True).run()
    (html,) = shown_solutions(app)
    given = sum(value != 0 for row in sample.grid for value in row)
    assert html.count('class="given"') == given
    assert html.count('class="solved"') == 13
    assert html.count("<td></td>") == 81 - given - 13
    assert any("Not a solution" in caption.value for caption in app.caption)


def test_unfinished_grid_is_not_offered_without_steps(app):
    solve_with_logic_engine(app, PUZZLES[5])
    assert "show_partial" not in [toggle.key for toggle in app.toggle]


def test_no_step_list_without_logic_steps(app):
    solve_with_logic_engine(app, PUZZLES[5])  # Stuck before the first step
    assert len(app.dataframe) == 0


def test_switching_from_logic_engine_to_search(app):
    solve_with_logic_engine(app, PUZZLES[4])
    app.selectbox(key="algorithm").set_value("MRV + Forward Checking").run()
    click(app, "solve")
    assert app.success[0].value == "Solved with MRV + Forward Checking."
    assert len(app.warning) == 0
    assert "Nodes explored" in [metric.label for metric in app.metric]


def test_unsolvable_puzzle_is_explained(loaded):
    type_in(loaded, 0, 2, "1")  # Breaks no rule, but the answer is 4
    assert len(loaded.error) == 0
    click(loaded, "solve")
    assert "has no solution" in loaded.error[0].value
    assert shown_solutions(loaded) == []


def test_time_limit_is_not_called_unsolvable(loaded, monkeypatch):
    monkeypatch.setattr(solver_page, "TIME_LIMIT", 0.0)
    click(loaded, "solve")
    assert "may still have a solution" in loaded.warning[0].value
    assert len(loaded.error) == 0


@pytest.mark.parametrize("check", ["is_solved", "preserves_givens"])
def test_wrong_answer_is_never_shown(loaded, monkeypatch, check):
    """Pretend that the solver made a mistake, by making one check fail."""
    monkeypatch.setattr(solver_page, check, lambda *grids: False)
    click(loaded, "solve")
    assert "returned a wrong answer" in loaded.error[0].value
    assert shown_solutions(loaded) == []


def test_several_solutions_are_mentioned(app, loaded):
    click(app, "clear")
    click(app, "solve")
    assert any("more than one solution" in info.value for info in app.info)


def test_unfinished_uniqueness_check_is_reported(loaded, monkeypatch):
    monkeypatch.setattr(solver_page, "UNIQUENESS_TIME_LIMIT", 0.0)
    click(loaded, "solve")
    assert len(shown_solutions(loaded)) == 1  # The solution itself is still correct
    assert "could not check" in loaded.info[0].value
    assert "only solution" in loaded.info[0].value


def test_unique_solution_needs_no_message(loaded):
    click(loaded, "solve")
    assert len(shown_solutions(loaded)) == 1
    assert len(loaded.info) == 0


def test_old_answer_disappears_when_the_puzzle_changes(loaded):
    click(loaded, "solve")
    assert shown_solutions(loaded)
    type_in(loaded, 0, 2, "4")
    assert shown_solutions(loaded) == []
    assert len(loaded.success) == 0


def test_solution_html_marks_given_and_solved_numbers(puzzle, solution):
    html = solution_html(puzzle, solution)
    assert is_solved(solution)
    assert html.count('class="given"') == 30
    assert html.count('class="solved"') == 51
    assert html.startswith('<table class="solution"><tr><td class="given">5</td>')


# --- Candidates ---

def test_candidates_are_shown_only_on_request(loaded):
    assert shown_solutions(loaded) == []
    loaded.toggle(key="show_candidates").set_value(True).run()
    assert not loaded.exception
    assert shown_solutions(loaded) == [candidates_html(EXAMPLE.grid)]


def test_candidates_match_the_candidate_code(puzzle):
    cells = candidates_html(puzzle).split("<td")[1:]
    assert len(cells) == 81
    for position, cell in enumerate(cells):
        row, col = divmod(position, 9)
        text = cell.split(">", 1)[1].split("</td>")[0]
        numbers = {int(character) for character in text if character.isdigit()}
        if puzzle[row][col]:
            assert numbers == {puzzle[row][col]}
        else:
            assert numbers == get_candidates(puzzle, row, col)


def test_candidates_of_empty_and_full_grids(empty_grid, solution):
    assert candidates_html(empty_grid).count("123<br>456<br>789") == 81
    assert 'class="notes"' not in candidates_html(solution)


def test_candidates_are_not_offered_for_an_invalid_puzzle(loaded):
    loaded.toggle(key="show_candidates").set_value(True).run()
    type_in(loaded, 0, 2, "x")
    assert not loaded.exception
    assert shown_solutions(loaded) == []


# --- Hints ---

def hinted_cells(app):
    """Return the CSS that highlights a hint, one item per highlighted cell."""
    return [h.proto.body for h in app.get("html") if LIGHT_AMBER in h.proto.body]


def test_hint_shows_cell_value_and_explanation(loaded, solution):
    click(loaded, "hint")
    assert not loaded.exception
    assert loaded.success[0].value == "Place 5 at row 5, column 5 (Naked Single)."
    metrics = {metric.label: metric.value for metric in loaded.metric}
    assert metrics == {"Cell": "Row 5, col 5", "Value": "5", "Rule": "Naked Single"}
    assert solution[4][4] == 5

    text = " ".join(item.value for item in loaded.markdown)
    for line in get_hint(EXAMPLE.grid).explanation:
        assert line in text


def test_hint_highlights_only_the_suggested_cell(loaded):
    assert hinted_cells(loaded) == []
    click(loaded, "hint")
    (css,) = hinted_cells(loaded)
    assert ".st-key-cell_4_4 input" in css
    assert css.count("st-key-cell") == 1


def test_hint_does_not_fill_in_the_grid(loaded):
    click(loaded, "hint")
    assert read_boxes(loaded) == as_boxes(EXAMPLE.grid)


def test_hidden_single_hint(app, hidden_single_grid):
    for r, c in [(1, 3), (2, 6), (3, 1), (6, 2)]:
        type_in(app, r, c, "5")
    click(app, "hint")
    assert app.success[0].value == "Place 5 at row 1, column 1 (Hidden Single)."
    assert ".st-key-cell_0_0 input" in hinted_cells(app)[0]


def test_no_hint_when_the_rules_find_nothing(app):
    app.selectbox(key="difficulty").set_value("Hard").run()
    app.selectbox(key="sample").select(PUZZLES[5]).run()
    click(app, "load")
    click(app, "hint")
    assert "No direct logical move was found" in app.info[0].value
    assert "Naked Singles and Hidden Singles" in app.info[0].value
    assert len(app.success) == 0
    assert hinted_cells(app) == []


def test_no_hint_when_an_earlier_number_is_wrong(puzzle, solution):
    """Find a wrong number that fools the logic engine but not the page."""
    fooled = 0
    for number in range(1, 10):
        for r, c in [(0, 2), (0, 3), (1, 1), (4, 1), (8, 0)]:
            grid = [row[:] for row in puzzle]
            grid[r][c] = number
            if number != solution[r][c] and get_hint(grid).deduction:
                fooled += 1
                hint = hints.find_hint(grid)
                assert hint.deduction is None
                assert "must be wrong" in hint.message
    assert fooled > 0  # Make sure the test really tested something


def test_solution_check_has_three_outcomes(puzzle, monkeypatch):
    assert hints.check_solvability(puzzle) is hints.Solvability.SOLVABLE
    monkeypatch.setattr(hints, "CHECK_TIME_LIMIT", 0.0)
    assert hints.check_solvability(puzzle) is hints.Solvability.UNKNOWN
    monkeypatch.undo()
    puzzle[0][2] = 1  # Breaks no rule, but the answer is 4
    assert hints.check_solvability(puzzle) is hints.Solvability.UNSOLVABLE


@pytest.mark.parametrize("outcome, message", [
    (hints.Solvability.SOLVABLE, "Place 5 at row 5, column 5"),
    (hints.Solvability.UNSOLVABLE, "must be wrong"),
    (hints.Solvability.UNKNOWN, "could not verify"),
])
def test_move_is_suggested_only_when_a_solution_is_confirmed(
        puzzle, monkeypatch, outcome, message):
    monkeypatch.setattr(hints, "check_solvability", lambda grid: outcome)
    hint = hints.find_hint(puzzle)
    assert message in hint.message
    assert (hint.deduction is not None) == (outcome is hints.Solvability.SOLVABLE)


def test_timeout_shows_a_message_instead_of_the_hint(loaded, monkeypatch):
    monkeypatch.setattr(hints, "CHECK_TIME_LIMIT", 0.0)
    click(loaded, "hint")
    assert not loaded.exception
    assert "could not verify" in loaded.info[0].value
    assert "try again" in loaded.info[0].value
    assert len(loaded.success) == 0
    assert len(loaded.metric) == 0
    assert hinted_cells(loaded) == []

    monkeypatch.undo()  # Trying again with enough time works
    click(loaded, "hint")
    assert "Place 5 at row 5, column 5" in loaded.success[0].value
    assert len(hinted_cells(loaded)) == 1


def test_hint_on_a_grid_without_a_solution(loaded, solution):
    type_in(loaded, 3, 1, "2")  # Breaks no rule, but the answer is 5
    grid = EXAMPLE.grid
    grid[3][1] = 2

    assert find_conflicts(grid) == []  # No row, column or box duplicate
    assert validate_puzzle(grid).is_valid
    assert hints.check_solvability(grid) is hints.Solvability.UNSOLVABLE
    # The logic engine alone would now suggest a wrong number.
    move = get_hint(grid).deduction
    assert move.number != solution[move.row][move.col]

    click(loaded, "hint")
    assert "must be wrong" in loaded.info[0].value
    assert len(loaded.success) == 0
    assert hinted_cells(loaded) == []


def test_hint_disappears_when_the_puzzle_changes(loaded):
    click(loaded, "hint")
    type_in(loaded, 4, 4, "5")
    assert hinted_cells(loaded) == []
    assert len(loaded.success) == 0


def test_apply_hint_fills_only_the_suggested_cell(loaded):
    click(loaded, "hint")
    click(loaded, "apply_hint")
    assert not loaded.exception
    expected = EXAMPLE.grid
    expected[4][4] = 5
    assert read_boxes(loaded) == as_boxes(expected)
    assert hinted_cells(loaded) == []  # The old hint is gone
    click(loaded, "hint")  # The next hint uses the new number
    assert "row 5, column 5" not in loaded.success[0].value


def test_hint_is_not_applied_after_a_last_moment_change(loaded):
    """The user types a number and presses Apply hint straight afterwards."""
    click(loaded, "hint")
    loaded.text_input(key="cell_0_2").set_value("4")  # Sent with the click
    click(loaded, "apply_hint")
    expected = EXAMPLE.grid
    expected[0][2] = 4
    assert read_boxes(loaded) == as_boxes(expected)


def test_apply_hint_is_offered_only_for_a_move(loaded):
    assert "apply_hint" not in [button.key for button in loaded.button]
    type_in(loaded, 0, 2, "1")  # Breaks no rule, but the answer is 4
    click(loaded, "hint")
    assert "apply_hint" not in [button.key for button in loaded.button]


def test_hint_and_solution_replace_each_other(loaded):
    click(loaded, "solve")
    click(loaded, "hint")
    assert shown_solutions(loaded) == []
    assert len(hinted_cells(loaded)) == 1
    click(loaded, "solve")
    assert len(shown_solutions(loaded)) == 1
    assert hinted_cells(loaded) == []


def test_hint_on_invalid_puzzle_shows_the_problem(loaded):
    type_in(loaded, 0, 2, "5")
    click(loaded, "hint")
    assert "appears 2 times" in loaded.error[0].value
    assert hinted_cells(loaded) == []
