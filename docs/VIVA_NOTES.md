# Viva Preparation

Understand the ideas; do not memorise the sentences. Open each file while you read
about it, and practise explaining it aloud in your own words.

**Contents:** [1. The project in one minute](#1-the-project-in-one-minute) ·
[2. Concepts](#2-concepts) · [3. Code walkthrough](#3-code-walkthrough) ·
[4. Questions about specific files](#4-questions-about-specific-files) ·
[5. Difficult questions](#5-difficult-questions) ·
[6. Practice tasks](#6-practice-tasks)

---

## 1. The project in one minute

Sudoku asks us to choose values that obey rules. We describe it as a **Constraint
Satisfaction Problem**. We solve it in two ways: **search**, which tries values and
undoes mistakes, and **logic**, which places a number only when a rule proves it.
We then measure how the methods compare.

---

## 2. Concepts

### Artificial Intelligence

- **Definition:** Building systems that do tasks which seem to need intelligence,
  such as reasoning, planning or learning.
- **In our project:** Classical AI: search, constraints and logic. There is **no
  machine learning**, because nothing is learned from data.
- **Advantage:** Every step can be explained and checked.
- **Limitation:** It only solves the kind of problem we described to it.

**Q: Is this really AI if it does not learn?** Yes. Search, constraint satisfaction
and logical reasoning are core AI topics. Learning is only one branch of AI.

### Constraint Satisfaction Problem (CSP)

- **Definition:** A problem described by variables, their domains, and constraints.
- **Why:** Once Sudoku is written this way, general CSP methods can solve it.

| Part | Meaning in Sudoku | Code |
|---|---|---|
| Variables | Empty cells | `get_empty_cells()` in `core/candidates.py` |
| Domains | Numbers still possible in a cell | `get_candidates()` in `core/candidates.py` |
| Constraints | No repeats in a row, column or box | `is_valid_move()` in `core/constraints.py` |

- **Example:** In the Wikipedia Example, row 1, column 3 has the domain {1, 2, 4}.
  Its row, column and box rule out the other six numbers.
- **Advantage:** The rules are separate from the solving method.
- **Limitation:** Describing the problem does not make it fast to solve.

**Q: How many cells affect one cell?** Twenty: 8 in the row, 8 in the column, and 4
more in the box. We call them *peers*.

**Q: Valid or solvable: what is the difference?** Valid means that no rule is broken
now. Solvable means that the grid can be completed. Our example with 2 at row 4,
column 2 is valid but not solvable.

### Backtracking and recursion

- **Definition:** Backtracking makes a choice, continues, and undoes the choice if
  it fails. Recursion means that a function calls itself.
- **How it works** (`_search()` in `algorithms/backtracking.py`):
  1. Find an empty cell. If there is none, the puzzle is solved.
  2. Try a number that breaks no rule.
  3. Call `_search()` again to solve the rest.
  4. If that fails, empty the cell and try the next number.
- **Base case:** No empty cell is left. Without a base case, recursion never ends.
- **Depth:** At most 82 calls (81 empty cells and the final check), far below
  Python's default limit of 1000.
- **Advantage:** With enough time, it finds a solution if one exists, or proves that
  none does.
- **Limitation:** It can repeat a lot of useless work.

**Q: What happens without `grid[row][col] = EMPTY`?** A failed number stays on the
grid. Later checks then use a wrong value, and the search can miss the solution.

### Uninformed and informed search

- **Uninformed:** Uses only the problem definition. Basic Backtracking takes the
  next cell in reading order. It is a form of depth-first search.
- **Informed:** Uses extra knowledge to make better choices.
- **Be careful:** MRV uses a heuristic, but not the kind A* uses. A* estimates the
  cost to reach the goal. MRV chooses *which variable to assign next*.

**Q: Why not A*?** A* finds the cheapest path. In Sudoku there is no cheaper or
longer solution: every solution fills the same number of cells.

### MRV (Minimum Remaining Values)

- **Definition:** Choose the empty cell with the fewest candidates.
- **Why it helps:** With 2 candidates there are few wrong choices, and mistakes are
  found sooner. This is the "fail first" idea.
- **Where:** `select_most_constrained_cell()` in `algorithms/mrv_solver.py`.
- **Example:** On the Wikipedia Example, MRV explored 52 nodes and Basic
  Backtracking 4,209.
- **Limitation:** At each node, our version examines the empty cells one by one and
  recalculates their candidates. It stops early only at a cell with no candidates,
  because no cell can have fewer. On Arto Inkala it explored fewer nodes but took longer (about 3,386 ms
  against 1,370 ms).

**Q: What if two cells have equally few candidates?** The first in reading order is
used, so the results are the same every time.

### Forward Checking

- **Definition:** After placing a number, remove it from the domains of its peers. If
  a peer has nothing left (a *domain wipeout*), undo the move at once.
- **Where:** `forward_check()` and `restore_domains()` in
  `algorithms/forward_checking.py`.
- **Advantage:** It updates only the affected cells, so each node is cheap. It was
  the fastest of the three search solvers on all six puzzles.
- **Limitation:** Every change must be undone exactly. It also looks only one step
  ahead, so it misses some problems between two empty cells.

**Q: Why are its backtracks equal to MRV's, but its nodes fewer?** Both make the same
choices in the same order, so they undo the same moves. MRV enters the dead state
and then notices. Forward Checking notices before entering it.

### Logic: inference and candidate elimination

- **Definition:** Inference derives new facts from known facts and rules.
- **Where:** `algorithms/logic_engine.py`. The rules are stored in `RULES`.
- **Candidate elimination:** A number is ruled out if a peer already has it.
  `find_blocker()` returns the exact cell responsible.

| Rule | IF | THEN |
|---|---|---|
| Naked Single | a cell has one candidate | it must contain that number |
| Hidden Single | a number has one possible place in a row, column or box | it must go there |

- **Forward chaining:** `solve_with_logic()` applies the rules, adds the new number,
  and repeats until nothing new is found.
- **Example:** Row 5, column 5 of the Wikipedia Example can only be 5.
- **Advantage:** It never guesses, and it can explain every step.
- **Limitation:** It is *incomplete*: it can stop before the puzzle is finished.

**Q: Why does it never backtrack?** It only places numbers that are proved, so there
is nothing to undo.

**Q: A Hidden Single cell may have several candidates. Why are we sure?** We look at
the number, not the cell. If a row needs a 5 and only one cell can take it, that
cell must be 5.

### Time complexity

- With *m* empty cells and up to 9 numbers each, the worst case is about **O(9^m)**.
- MRV and Forward Checking do not change this worst case. They usually make the
  explored part much smaller.
- Checking one move costs a constant amount, because the grid is always 9×9.
- Memory is small: the search stores one grid and at most one call per empty cell.

**Q: Then why is it fast in practice?** The constraints remove most choices early, so
only a tiny part of the possible tree is visited.

### Performance evaluation and baseline comparison

- **Baseline:** The simple method that others are compared with. Ours is Basic
  Backtracking.
- **Measured:** Time, nodes, backtracks and success. For logic: deductions.
- **Fairness:** Same puzzles, same computer, 5 runs in rounds, median time, and
  validation not timed. Every answer is checked.
- **Where:** `evaluation/benchmark.py`.

**Q: Why the median and not the average?** One slow run, perhaps caused by another
program, changes the average a lot but hardly changes the median.

**Q: Which algorithm is best?** On our six puzzles, MRV + Forward Checking was the
fastest search solver. Six puzzles cannot prove that this is always true.

### Streamlit

- **What:** A Python library that turns a script into a web page.
- **Key idea:** The whole script runs again after every action. `st.session_state`
  keeps the values that must survive.
- **Where:** `app.py` and `ui/`.

**Q: Why does an old solution disappear when the puzzle changes?** We store the
puzzle together with its result, and show the result only while the two match.

### Pytest

- **What:** A tool that runs functions whose names start with `test_`.
- **Key ideas:** `assert` states what must be true. A *fixture* prepares data.
  *Parametrize* repeats a test with different inputs.
- **Where:** `tests/`. Shared grids are in `tests/conftest.py`.

**Q: Do passing tests prove that the program is correct?** No. They show that the
checked cases work. We also broke the code on purpose in temporary copies, to see
that the tests can fail.

---

## 3. Code walkthrough

Follow one click on **Solve** with MRV + Forward Checking:

1. `app.py` sees that the solver page is selected and calls `solver_page.show()`.
2. `show_input_grid()` in `ui/sudoku_grid.py` draws 81 boxes and returns a grid.
3. `validate_puzzle()` in `core/validator.py` checks the shape, the values, the
   duplicates and the dead-end cells.
4. `_solve()` in `ui/solver_page.py` calls `solve()` in
   `algorithms/forward_checking.py`.
5. `run_search()` in `algorithms/common.py` copies the grid and starts the clock.
6. `_search()` builds the domains with `get_all_candidates()`.
7. `_search_with_domains()` counts a node, chooses the smallest domain, places a
   number, calls `forward_check()`, and then calls itself.
8. On failure, `restore_domains()` returns the removed numbers.
9. A `SolveResult` returns with the status, measurements and solution.
10. The page checks the answer again with `is_solved()` and `preserves_givens()`,
    and draws it.

For **Hint**, follow `find_hint()` in `ui/hints.py`: `get_hint()` finds a deduction,
then `check_solvability()` confirms that the grid has a solution. **Apply hint** calls
`place_number()` in `ui/sudoku_grid.py`.

---

## 4. Questions about specific files

**`core/constraints.py`: why does `get_box_start(4, 7)` return `(3, 6)`?**
`4 // 3 = 1` and `1 * 3 = 3`. `7 // 3 = 2` and `2 * 3 = 6`. This gives the top-left
cell of the box.

**`core/constraints.py`: why does `is_valid_move()` skip the cell itself?**
Otherwise a number already in the cell would conflict with itself.

**`core/candidates.py`: why use sets?**
Removing the used numbers is one step: `set(DIGITS) - used`. Repeats do not matter.

**`core/validator.py`: why check `bool` separately?**
Python treats `True` as the number 1, so it would pass as a valid number.

**`core/metrics.py`: why use a `with` block?**
The clock stops even if the search ends with an error, such as the time limit.

**`core/metrics.py`: why are there three statuses?**
Running out of time is not proof that a puzzle is unsolvable.

**`algorithms/common.py`: why does it copy the puzzle?**
The search changes the grid. The copy protects the user's original puzzle.

**`algorithms/forward_checking.py`: why is `PEERS` calculated once?**
The search needs the peers thousands of times, and they never change.

**`algorithms/solution_counter.py`: why stop at two solutions?**
Two are enough to know that a puzzle is not unique. An empty grid has far too many
solutions to count them all.

**`algorithms/logic_engine.py`: are the explanations written in advance?**
The sentence patterns are. The cells, numbers and reasons are read from the grid.

**`evaluation/difficulty.py`: how is a puzzle labelled?**
Easy: Naked Singles are enough. Medium: Hidden Singles are also needed. Hard: both
rules get stuck. The number of empty cells does not decide it.

**`ui/hints.py`: why are there three outcomes?**
Solvable, unsolvable and unknown. Only a confirmed solution allows a hint.

**`ui/sudoku_grid.py`: why does `place_number()` compare the grid with the puzzle?**
The user may type a number and press **Apply hint** straight afterwards. The hint was
made for the older grid, so it might no longer be correct. Then nothing is placed.

**`ui/sudoku_grid.py`: how does the app know which numbers were typed?**
`set_board()` remembers the grid that was loaded. `find_typed_cells()` returns the
cells that differ from it.

**`ui/puzzle_file.py`: why does it not check for duplicates?**
It checks only the format of the file. The solver page validates every grid, wherever
it came from, so the Sudoku rules stay in one place.

**`ui/solver_page.py`: what if the check for a second solution runs out of time?**
The solution is still correct, but the app says that it could not check whether it is
the only one. Unknown is not the same as "no".

**`ui/comparison.py`: why is the Logic Engine sometimes missing from the time chart?**
It did not finish, so its time is not a solving time.

---

## 5. Difficult questions

**Did AI write this code?**
Answer truthfully. Claude generated the code, as recorded in `AI_USAGE.md`. Explain
what you reviewed, tested, corrected and learned. For example, a team review found
that a timeout was treated as "solvable".

**MRV is called an improvement. Why was it slower on three puzzles?**
Each node costs more, because MRV examines the empty cells and recalculates their
candidates, unless it stops early at a cell with none. The saving in nodes was not
large enough to pay for that.

**Can the logic engine prove that a puzzle is unsolvable?**
Only in clear cases, such as a number with no place left in a row. Usually, getting
stuck proves nothing, and a full search is needed.

**What if the search reaches 30 seconds?**
The result is "Limit reached". The answer is unknown.

**How would this work for a 16×16 Sudoku?**
The method is the same, but `SIZE`, `BOX_SIZE`, the input grid and the display must
change, and the search space becomes far larger.

**Where is this useful outside Sudoku?**
Exam timetables, staff rosters and register allocation in compilers are all
constraint satisfaction problems.

---

## 6. Practice tasks

Do these without help. They are good preparation for "change this code" questions.

1. Work out by hand the candidates of row 1, column 3 in the Wikipedia Example.
2. Remove the undo line from `backtracking.py`, run the tests, and explain which
   ones fail. Then put the line back.
3. Change `len(candidates) < len(best[1])` to `>` in `mrv_solver.py`. Predict the
   effect on the nodes, then solve one puzzle in the app. It can reach the 30-second
   limit: explain why. Then change it back.
4. Explain to a teammate why a stuck logic engine and an unsolvable puzzle differ.
5. Each member: explain a file that another member is responsible for.
