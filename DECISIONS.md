# Technical Decisions

Each section says what was chosen, why, what else was considered, and the cost.
Measured numbers come from [the saved benchmark](docs/benchmark_results.md).

## 1. Python

- **Why:** It is readable, familiar to AI students, and has free libraries for
  the interface, charts and tests.
- **Alternatives:** C++ or Java would run the searches faster, but they need more
  code and make a quick interface harder.
- **Cost:** Python is slow for heavy search. Basic Backtracking took about 2.1
  seconds on Euler Grid 6.

## 2. Sudoku as a Constraint Satisfaction Problem

- **Why:** Sudoku fits the definition exactly: empty cells are variables, possible
  numbers are domains, and the row, column and box rules are constraints.
- **Alternatives:** Trying every full grid is hopeless. A neural network could
  give wrong answers and could not explain them.
- **Cost:** The hardest cases can still take exponential time.

## 3. Three separate search solvers

| Solver | Why it is included | Weakness |
|---|---|---|
| Basic Backtracking | Simple and always correct, so it is a fair baseline | Explores many useless states |
| MRV Backtracking | Shows what one good heuristic does | Recalculates the empty cells' candidates at each node, stopping early only at a cell with none |
| MRV + Forward Checking | Detects dead ends early and updates only the affected cells | More code: every change to a domain must be undone |

- **Alternatives:** Arc consistency (AC-3), Dancing Links and SAT solvers can be
  very fast, but are harder to explain. A* suits path-finding, where a cost to the
  goal can be estimated. In Sudoku every solution has the same depth.
- **Is MRV "informed search"?** Not in the A* sense. It does not estimate the
  distance to a goal. It is a *variable-ordering heuristic* for CSPs.

## 4. A logic engine with two rules

- **Why:** Naked Singles and Hidden Singles are easy to explain and can prove a
  number without guessing. They also define the difficulty labels.
- **Alternatives:** Naked Pairs, X-Wing and other rules would solve more puzzles,
  but each adds code to explain and test.
- **Cost:** The engine finishes 4 of the 6 sample puzzles.

## 5. Checking the grid before giving a hint

- **Why:** The logic engine trusts the numbers on the grid. If 2 is typed at row
  4, column 2 of the Wikipedia Example, no rule is broken, but the engine would
  suggest a wrong number. A search first confirms that a solution exists.
- **Cost:** A little extra time. If the search takes more than 5 seconds, no hint
  is shown.

## 6. Definitions of the measurements

- A **node** is one search state entered. A **backtrack** is one assignment undone.
- MRV and Forward Checking therefore have equal backtracks: they make the same
  choices. Forward Checking only avoids entering states that are already dead.
- Times are the median of 5 runs, taken in rounds. A median is not distorted by
  one unusually slow run.

## 7. Plain lists instead of NumPy for the grid

- **Why:** The solvers read one cell at a time, and plain lists are simple and
  well suited to that. NumPy is used for the benchmark medians.

## 8. Puzzles in a Python file

- **Why:** Six fixed puzzles do not need a database or a JSON loader. The original
  plan used JSON files and a solutions file. Solutions are now calculated and
  checked by the program, so they cannot disagree with the puzzles.

## 9. Plotly and Matplotlib

- **Why:** Plotly makes the interactive charts in the app. Matplotlib makes the
  image files for the documentation.

---

# Tools explored beyond the classroom

## Streamlit (interactive application)

- **What it does:** Turns a Python script into a web page, without HTML or
  JavaScript.
- **Why selected:** The whole project stays in one language and runs locally.
- **Alternatives:** Tkinter looks dated and has no built-in charts. Flask or
  Django would need separate web code.
- **How it was used:** `st.text_input` makes the 81 cells, `st.button` starts
  actions, and `st.session_state` remembers the puzzle. For example:

  ```python
  solve_clicked = solve_column.button("Solve", key="solve", type="primary", width="stretch")
  ```

- **Limitations found:** The whole script runs again after every action, so state
  must be saved. It also forgets the boxes of a page that is not on screen. The
  grid needed custom CSS, and times in the app were roughly double the benchmark.
- **How it improves the project:** Anyone can use and test the algorithms without
  reading code.

## Pytest (automated testing)

- **What it does:** Finds and runs functions whose names start with `test_`, and
  shows exactly which check failed.
- **Why selected:** Tests are plain `assert` statements.
- **Alternative:** Python's built-in `unittest` works, but needs more code.
- **How it was used:** *Fixtures* share example grids. *Parametrize* runs one test
  on several inputs. This fixture in `tests/test_edge_cases.py` runs a test on all
  three solvers:

  ```python
  @pytest.fixture(params=[backtracking, mrv_solver, forward_checking],
                  ids=["basic", "mrv", "forward_checking"])
  def solver(request):
      return request.param
  ```

- **Limitations found:** Tests check only what we think of. The interface tests
  passed while grid lines were missing on screen; only screenshots showed it.
- **How it improves the project:** The full suite can be repeated after every
  change. See [docs/TESTING.md](docs/TESTING.md) for results.
