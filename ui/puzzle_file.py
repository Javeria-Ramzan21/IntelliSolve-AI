"""Saves the puzzle as a small text file and opens it again.

The file has nine lines of nine digits, and 0 means an empty cell. It can be
read and changed in Notepad.
"""

import streamlit as st

from core.constraints import EMPTY, SIZE
from ui.sudoku_grid import set_board

FILE_DIGITS = "0123456789"


def puzzle_to_text(grid):
    """Return the grid as nine lines of digits."""
    return "\n".join("".join(str(value) for value in row) for row in grid) + "\n"


def text_to_puzzle(data):
    """Turn the bytes of a file into a grid.

    Raises ValueError with a message for the user if the format is wrong. It
    does not check Sudoku rules: the solver page does that for every puzzle.
    """
    try:
        text = data.decode("utf-8-sig")  # Notepad may add an invisible mark
    except UnicodeDecodeError:
        raise ValueError("This is not a text file.") from None

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) != SIZE:
        raise ValueError(f"The file must have {SIZE} lines, but it has {len(lines)}.")
    for number, line in enumerate(lines, start=1):
        if len(line) != SIZE:
            raise ValueError(
                f"Line {number} must have {SIZE} digits, but it has {len(line)}."
            )
        for character in line:
            if character not in FILE_DIGITS:
                raise ValueError(
                    f"Line {number} contains {character!r}. Use only 0 to 9."
                )
    return [[int(character) for character in line] for line in lines]


def show_puzzle_file(puzzle):
    """Draw the buttons that save the current puzzle or open a saved one."""
    values = [value for row in puzzle for value in row]
    can_save = any(value != EMPTY for value in values) and all(
        isinstance(value, int) for value in values  # A typed letter is kept as text
    )
    with st.expander("Save or open a puzzle file"):
        st.download_button(
            "Save puzzle", puzzle_to_text(puzzle), "sudoku.txt", "text/plain",
            key="save_file", disabled=not can_save, on_click="ignore",
        )
        file = st.file_uploader("Puzzle file: 9 lines of 9 digits, 0 for empty",
                                type="txt", key="puzzle_file")
        if file is None:
            return
        try:
            opened = text_to_puzzle(file.getvalue())
        except ValueError as problem:
            st.error(f"**The file could not be opened.** {problem}")
            return
        st.button("Open this puzzle", key="open_file", on_click=set_board,
                  args=(opened,))
