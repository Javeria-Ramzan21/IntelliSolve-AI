"""Colours and CSS for the whole app, kept in one place."""

import streamlit as st

from core.constraints import BOX_SIZE, SIZE

NAVY = "#0F2742"
TEAL = "#0F766E"
LIGHT_TEAL = "#E6F4F1"
BLUE = "#DBEAFE"
GREY = "#CBD5E1"
RED = "#B91C1C"
LIGHT_RED = "#FEE2E2"
AMBER = "#B45309"
LIGHT_AMBER = "#FDE68A"


def cell_key(row, col):
    """Return the name Streamlit uses for one input cell.

    Streamlit also adds it to the page as the CSS class "st-key-<name>".
    """
    return f"cell_{row}_{col}"


def _input_selector(cells):
    """Return a CSS selector for the input boxes of the given cells."""
    return ", ".join(f".st-key-{cell_key(r, c)} input" for r, c in cells)


def _thick_line_css():
    """Return CSS for the lines that separate the 3x3 boxes."""
    inner_edges = (BOX_SIZE - 1, 2 * BOX_SIZE - 1)  # Columns/rows 3 and 6
    right = [(r, c) for r in range(SIZE) for c in inner_edges]
    bottom = [(r, c) for r in inner_edges for c in range(SIZE)]
    return (
        f"{_input_selector(right)} {{ border-right: 3px solid {NAVY} !important; }}"
        f"{_input_selector(bottom)} {{ border-bottom: 3px solid {NAVY} !important; }}"
    )


APP_CSS = f"""
.block-container {{ max-width: 1100px; padding-top: 3rem; }}

/* Smaller than the default, so that long times are not cut off */
[data-testid="stMetricValue"] {{ font-size: 1.4rem; }}

/* Input grid */
.st-key-sudoku_grid {{ max-width: 460px; border: 3px solid {NAVY}; }}
.st-key-sudoku_grid [data-testid="stColumn"] {{ min-width: 0; }}
.st-key-sudoku_grid [data-testid="stTextInput"] div {{
    border: none; border-radius: 0; height: 48px; min-height: 0; padding: 0;
    background: transparent; box-shadow: none;
}}
.st-key-sudoku_grid [data-testid="InputInstructions"] {{ display: none; }}
.st-key-sudoku_grid input {{
    height: 48px; padding: 0; text-align: center; box-sizing: border-box;
    font-size: 1.35rem; font-weight: 700; color: {NAVY}; background: white;
    border: 1px solid {GREY} !important; border-radius: 0;
}}
.st-key-sudoku_grid input:focus {{
    background: {BLUE}; outline: 3px solid {TEAL}; outline-offset: -3px;
}}
{_thick_line_css()}

/* Solution grid */
.solution {{ border-collapse: collapse; border: 3px solid {NAVY};
    width: 100%; max-width: 460px; table-layout: fixed; margin: 0; }}
.solution td {{ height: 48px; padding: 0; text-align: center;
    font-size: 1.35rem; border: 1px solid {GREY}; }}
.solution td:nth-child(3n) {{ border-right: 3px solid {NAVY}; }}
.solution tr:nth-child(3n) td {{ border-bottom: 3px solid {NAVY}; }}
.solution .given {{ color: {NAVY}; font-weight: 700; background: #F1F5F9; }}
.solution .notes {{ color: #475569; font-size: 0.72rem; line-height: 1.15;
    font-family: Consolas, monospace; letter-spacing: 0.35em; padding-left: 0.35em; }}
.solution .solved {{ color: {TEAL}; font-weight: 500; background: {LIGHT_TEAL}; }}
"""


def apply_styles():
    """Add the app's CSS to the current page."""
    st.html(f"<style>{APP_CSS}</style>")


def highlight_typed_cells(cells):
    """Show numbers the user added in teal, like the solver's numbers."""
    if cells:
        st.html(f"<style>{_input_selector(cells)} {{ color: {TEAL}; "
                f"background: {LIGHT_TEAL}; }}</style>")


def highlight_problem_cells(cells):
    """Colour the given input cells red."""
    if cells:
        st.html(
            f"<style>{_input_selector(sorted(cells))} "
            f"{{ background: {LIGHT_RED} !important; color: {RED} !important; }}"
            "</style>"
        )


def highlight_hint_cell(cell):
    """Colour the input cell suggested by a hint."""
    st.html(
        f"<style>{_input_selector([cell])} {{ background: {LIGHT_AMBER}; "
        f"outline: 3px solid {AMBER}; outline-offset: -3px; }}</style>"
    )
