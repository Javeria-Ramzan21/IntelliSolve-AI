"""The home page."""

from pathlib import Path

import streamlit as st

LOGO = Path(__file__).resolve().parent.parent / "assets" / "logo.png"

CONCEPTS = (
    ("Constraint Satisfaction",
     "Empty cells are variables, possible numbers are their domains, and the "
     "Sudoku rules are the constraints."),
    ("Search",
     "Three solvers explore possible numbers: Basic Backtracking, MRV, and MRV "
     "with Forward Checking."),
    ("Logic",
     "IF-THEN rules prove numbers without guessing. They produce the hints, "
     "and the reason given for each one."),
)

TEAM = (
    ("Javeria Ramzan", "F2024376064"),
    ("Malaika Ramzan", "F2024376327"),
    ("Meer Haseeb", "F2024376350"),
)


def show(open_solver, open_comparison):
    """Draw the page. The two functions switch to the other pages."""
    logo_column, title_column = st.columns([1, 4], vertical_alignment="center")
    logo_column.image(str(LOGO), width=130)
    with title_column:
        st.title("IntelliSolve")
        st.write("**Intelligent Sudoku Solver & Hint System**")
        st.write("Enter a Sudoku puzzle, check it for mistakes, get an explained "
                 "hint, or let an AI algorithm solve it.")
        st.button("Start Solving", key="start", type="primary", on_click=open_solver)

    st.header("The AI behind it")
    for column, (title, text) in zip(st.columns(len(CONCEPTS)), CONCEPTS):
        with column.container(border=True, height="stretch"):
            st.subheader(title)
            st.write(text)

    st.header("Compare the algorithms")
    st.write("Run all four algorithms on the same puzzle. See which ones finish, how "
             "much work they do, and how long they take.")
    st.button("Compare Algorithms", key="open_compare", on_click=open_comparison)

    st.header("About the project")
    st.write(
        "IntelliSolve is a Complex Computing Problem project for the course "
        "Introduction to Artificial Intelligence (5th semester) at the School of "
        "Artificial Intelligence, University of Management and Technology (UMT), "
        "Lahore."
    )

    st.header("Team")
    for column, (name, student_id) in zip(st.columns(len(TEAM)), TEAM):
        with column.container(border=True):
            st.write(f"**{name}**")
            st.caption(student_id)
