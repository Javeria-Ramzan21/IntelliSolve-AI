"""Tests for saving a puzzle as a text file and opening it again."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from data.puzzles import PUZZLES
from ui.puzzle_file import puzzle_to_text, text_to_puzzle

APP = str(Path(__file__).resolve().parent.parent / "app.py")


@pytest.fixture
def app():
    """The app, open on the solver page with an empty grid."""
    app = AppTest.from_file(APP, default_timeout=60).run()
    return app.radio(key="page").set_value("Solve a Puzzle").run()


def read_boxes(app):
    return [[int(app.text_input(key=f"cell_{r}_{c}").value or 0) for c in range(9)]
            for r in range(9)]


@pytest.mark.parametrize("sample", PUZZLES, ids=lambda p: p.name)
def test_saved_puzzle_opens_unchanged(sample):
    text = puzzle_to_text(sample.grid)
    assert text.splitlines()[0] == "".join(str(value) for value in sample.grid[0])
    assert text_to_puzzle(text.encode()) == sample.grid


def test_files_changed_in_notepad_can_be_opened(puzzle):
    """Windows line endings, the invisible mark and blank lines are harmless."""
    text = "\r\n" + puzzle_to_text(puzzle).replace("\n", "  \r\n") + "\r\n"
    assert text_to_puzzle(text.encode("utf-8-sig")) == puzzle


GOOD_LINE = "530070000\n"


@pytest.mark.parametrize("data, message", [
    (b"", "must have 9 lines, but it has 0"),
    (GOOD_LINE.encode() * 8, "must have 9 lines, but it has 8"),
    (GOOD_LINE.encode() * 10, "must have 9 lines, but it has 10"),
    ((GOOD_LINE * 8 + "12345678").encode(), "Line 9 must have 9 digits, but it has 8"),
    ((GOOD_LINE * 8 + "12345678x").encode(), "Line 9 contains 'x'"),
    ((GOOD_LINE * 8 + "12345678²").encode(), "Line 9 contains '²'"),
    (b"\xff\xfe\x00\x81", "not a text file"),
])
def test_wrong_files_are_explained(data, message):
    with pytest.raises(ValueError, match=message):
        text_to_puzzle(data)


def test_uploaded_puzzle_replaces_the_grid_only_after_the_button(app):
    sample = PUZZLES[4]
    data = puzzle_to_text(sample.grid).encode()
    app.file_uploader(key="puzzle_file").set_value(("p.txt", data, "text/plain")).run()
    assert not app.exception
    assert read_boxes(app) == [[0] * 9] * 9
    app.button(key="open_file").click().run()
    assert read_boxes(app) == sample.grid


def test_wrong_upload_changes_nothing(app):
    app.button(key="load").click().run()
    before = read_boxes(app)
    app.file_uploader(key="puzzle_file").set_value(("p.txt", b"hello", "text/plain")).run()
    assert "could not be opened" in app.error[0].value
    assert "open_file" not in [button.key for button in app.button]
    assert read_boxes(app) == before


def test_saving_needs_numbers_and_no_letters(app):
    def is_disabled():
        return app.get("download_button")[0].proto.disabled

    assert is_disabled()  # Empty grid
    app.button(key="load").click().run()
    assert not is_disabled()
    app.text_input(key="cell_0_2").set_value("x").run()
    assert not app.exception
    assert is_disabled()
