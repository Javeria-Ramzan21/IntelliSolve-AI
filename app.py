"""Starts IntelliSolve and switches between its pages.

Run it from the project folder:

    .venv/Scripts/python.exe -m streamlit run app.py
"""

import streamlit as st

from ui import comparison, dashboard, solver_page
from ui.styles import apply_styles

HOME = "Home"
SOLVE = "Solve a Puzzle"
COMPARE = "Compare Algorithms"


def open_solver():
    """Switch to the solver page. Runs when Start Solving is pressed."""
    st.session_state["page"] = SOLVE


def open_comparison():
    """Switch to the comparison page. Runs when its button is pressed."""
    st.session_state["page"] = COMPARE


st.set_page_config(page_title="IntelliSolve", page_icon=str(dashboard.LOGO),
                   layout="wide")
apply_styles()

with st.sidebar:
    st.title("IntelliSolve")
    page = st.radio("Go to", (HOME, SOLVE, COMPARE), key="page")

if page == HOME:
    dashboard.show(open_solver, open_comparison)
elif page == SOLVE:
    solver_page.show()
else:
    comparison.show()
