"""The 9x9 input grid and the read-only solution grid.

Streamlit runs the whole script again after every click, and it forgets the
boxes of a page that is not on screen. So the puzzle is kept in our own
"board" (nine lists of text), and the boxes are refilled from it.
"""

import streamlit as st

from core.candidates import get_all_candidates
from core.constraints import BOX_SIZE, DIGITS, EMPTY, SIZE
from ui.styles import cell_key, highlight_typed_cells

BOARD = "board"
LOADED = "loaded_grid"  # The puzzle as it was loaded, before the user added numbers
DIGIT_TEXT = tuple("123456789")


def text_to_value(text):
    """Turn the text of one box into a grid value.

    Anything other than a digit is returned unchanged, so that the validator
    can report it. This file does not decide what is allowed.
    """
    text = text.strip()
    if text in ("", "0"):
        return EMPTY
    return int(text) if text in DIGIT_TEXT else text


def set_board(grid):
    """Replace the whole puzzle. Empty cells become blank boxes.

    Use it from a button's on_click, which runs before the boxes are drawn.
    """
    board = [["" if value == EMPTY else str(value) for value in row] for row in grid]
    st.session_state[BOARD] = board
    st.session_state[LOADED] = [list(row) for row in grid]
    for row in range(SIZE):
        for col in range(SIZE):
            st.session_state[cell_key(row, col)] = board[row][col]


def clear_board():
    """Empty every cell."""
    set_board([[EMPTY] * SIZE for _ in range(SIZE)])


def place_number(puzzle, row, col, number):
    """Write one number into the grid, if the grid still equals puzzle.

    The user may type something just before pressing the button. Then the number
    was suggested for an older grid, so nothing is placed. Like set_board(), use
    it from a button's on_click.
    """
    boxes = [
        [text_to_value(st.session_state[cell_key(r, c)]) for c in range(SIZE)]
        for r in range(SIZE)
    ]
    if boxes == puzzle:
        st.session_state[cell_key(row, col)] = str(number)


def current_grid():
    """Return the puzzle as a grid, even when its page is not on screen."""
    if BOARD not in st.session_state:
        clear_board()
    return [[text_to_value(text) for text in row] for row in st.session_state[BOARD]]


def find_typed_cells(loaded, grid):
    """Return the cells whose number was typed into a loaded puzzle.

    In a puzzle that was typed from the start, every number is a given number,
    so there is nothing to tell apart.
    """
    if all(value == EMPTY for row in loaded for value in row):
        return []
    return [
        (row, col)
        for row in range(SIZE)
        for col in range(SIZE)
        if grid[row][col] not in (EMPTY, loaded[row][col])
    ]


def show_input_grid():
    """Draw the 81 boxes and return the current grid."""
    if BOARD not in st.session_state:
        clear_board()
    board = st.session_state[BOARD]

    with st.container(key="sudoku_grid", gap=None):
        for row in range(SIZE):
            columns = st.columns(SIZE, gap=None, wrap=False)
            for col in range(SIZE):
                key = cell_key(row, col)
                if key not in st.session_state:  # Back from another page
                    st.session_state[key] = board[row][col]
                board[row][col] = columns[col].text_input(
                    f"Row {row + 1}, column {col + 1}",
                    key=key,
                    max_chars=1,
                    label_visibility="collapsed",
                )

    grid = current_grid()
    typed = find_typed_cells(st.session_state[LOADED], grid)
    highlight_typed_cells(typed)
    if typed:
        st.caption("Dark numbers were loaded. Teal numbers were added by you.")
    return grid


def solution_html(puzzle, solution):
    """Return a full or partly filled grid as an HTML table.

    Given numbers and solved numbers get different CSS classes. Cells that are
    still empty stay blank.
    """
    def cell_html(row, col):
        if solution[row][col] == EMPTY:
            return "<td></td>"
        style = "solved" if puzzle[row][col] == EMPTY else "given"
        return f'<td class="{style}">{solution[row][col]}</td>'

    rows = []
    for row in range(SIZE):
        cells = "".join(cell_html(row, col) for col in range(SIZE))
        rows.append(f"<tr>{cells}</tr>")
    return f'<table class="solution">{"".join(rows)}</table>'


def _notes_html(options):
    """Return candidates as three short lines, each number in its usual place."""
    marks = [str(number) if number in options else "&nbsp;" for number in DIGITS]
    lines = [marks[i:i + BOX_SIZE] for i in range(0, SIZE, BOX_SIZE)]
    return "<br>".join("".join(line) for line in lines)


def candidates_html(puzzle):
    """Return the puzzle as an HTML table, with candidates in the empty cells."""
    candidates = get_all_candidates(puzzle)
    rows = []
    for row in range(SIZE):
        cells = "".join(
            f'<td class="notes">{_notes_html(candidates[row, col])}</td>'
            if puzzle[row][col] == EMPTY
            else f'<td class="given">{puzzle[row][col]}</td>'
            for col in range(SIZE)
        )
        rows.append(f"<tr>{cells}</tr>")
    return f'<table class="solution">{"".join(rows)}</table>'
