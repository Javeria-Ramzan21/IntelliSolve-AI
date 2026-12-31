# IntelliSolve – Intelligent Sudoku Solver & Hint System

A university AI project that solves Sudoku puzzles, explains logical hints and
compares algorithms.

> **Status: Phase 7 of 8 (Hints and comparison).** The app can check and solve
> puzzles, give explained hints and compare all four algorithms. The remaining
> documentation and viva notes are part of Phase 8.

## AI concepts

1. **Constraint Satisfaction Problem:** Sudoku as variables, domains and constraints.
2. **Search:** Basic Backtracking, MRV, and MRV with Forward Checking.
3. **Logic:** Naked Singles, Hidden Singles and candidate elimination.

## Installation (Windows, PowerShell)

You need Python 3.13. Run these commands from the project folder:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Using the full `.venv` path guarantees the right Python, even if the `python`
command on your computer points to a different installation.

## Check the setup

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -v
```

## Run the app

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The app opens in your browser at http://localhost:8501. If Streamlit asks for an
email address the first time, press Enter to skip it. Press Ctrl+C in the terminal
to stop the app.

### Pages

| Page | What it does |
|---|---|
| Home | Introduces the project and the team |
| Solve a Puzzle | Load or type a puzzle, check it, get a hint, or solve it with any of the four algorithms |
| Compare Algorithms | Run all four algorithms on one puzzle and compare the results |

**Hints.** The Hint button suggests one number, highlights its cell and explains
which rule proves it. The app never guesses: if Naked Singles and Hidden Singles
find nothing, it says so. Before showing a hint, it also checks that the grid can
still be solved, because a wrong number entered earlier would make hints wrong.
If that check runs out of time, no hint is shown, because the answer is unknown.

**Comparison.** All four algorithms run on the same puzzle: a sample, or the one
you typed. Measurements that do not apply are shown as N/A. If the Logic Engine
gets stuck, it is marked "Stuck (not solved)" and left out of the time chart,
because it did not finish the same job. Times in the app are usually slower than
the benchmark results below, because the app itself also uses the computer.

## Folders

| Folder | Purpose |
|---|---|
| `core/` | Sudoku rules, candidates, validation and metrics |
| `algorithms/` | Search solvers and logic engine |
| `data/` | The six sample puzzles |
| `evaluation/` | Difficulty labels and the benchmark |
| `app.py` | Starts the app and switches between pages |
| `ui/` | Streamlit screens |
| `assets/` | Logo |
| `tests/` | Automated tests |

## Sample puzzles

The six sample puzzles in `data/puzzles.py` are intended to correspond to the Wikipedia Sudoku example, four grids from Project Euler Problem 96, and a hard puzzle attributed to Arto Inkala. Their original sources still need verification.

**Exactly one solution.** `algorithms/solution_counter.py` searches for solutions
and stops as soon as it finds a second one. A puzzle is accepted only if the count
is exactly 1. The tests check all six puzzles this way. The logic engine is not
used for this, because it can stop before a puzzle is finished.

## Difficulty criteria

`evaluation/difficulty.py` labels a puzzle by the reasoning it needs, not by how
many cells are empty:

| Label | Rule |
|---|---|
| Easy | Naked Singles alone solve it |
| Medium | Naked Singles are not enough, but adding Hidden Singles solves it |
| Hard | Both rules together get stuck, so it needs search |

Measurements for the sample puzzles (search effort is for MRV + Forward Checking):

| Puzzle | Label | Empty cells | Naked Singles | Hidden Singles | Search nodes | Search backtracks |
|---|---|---|---|---|---|---|
| Wikipedia Example | Easy | 51 | 51 | 0 | 52 | 0 |
| Euler Grid 1 | Easy | 49 | 49 | 0 | 50 | 0 |
| Euler Grid 2 | Medium | 51 | 38 | 13 | 56 | 5 |
| Euler Grid 3 | Medium | 53 | 33 | 20 | 111 | 63 |
| Euler Grid 6 | Hard | 57 | 1 | 12 | 328 | 303 |
| Arto Inkala | Hard | 60 | 0 | 0 | 9,180 | 10,041 |

These labels are our own definition. Newspapers and websites may use others.

## Benchmark

```powershell
.\.venv\Scripts\python.exe -m evaluation.benchmark
```

**Method:** Each algorithm solves each puzzle 5 times, in rounds, and the median
time is reported. Validation is not timed. Every answer is checked against the
Sudoku rules and the given numbers.

- A **node** is one search state entered.
- A **backtrack** is one assignment undone.
- A **deduction** is one number proved by a logic rule.
- **N/A** means the metric does not apply to that algorithm.

### Measured results

Measured on 31 December 2026 with Python 3.13.13, Windows 10, an Intel Core
i5-7200U (2.50 GHz) and 6 GB of RAM. Nodes, backtracks and deductions are the same
in every run. Times will differ on other computers and vary between runs.

| Puzzle            | Difficulty | Algorithm              | Solved | Median ms | Min-max ms        | Nodes  | Backtracks | Deductions | Solved without guessing |
| ----------------- | ---------- | ---------------------- | ------ | --------- | ----------------- | ------ | ---------- | ---------- | ----------------------- |
| Wikipedia Example | Easy       | Basic Backtracking     | Yes    | 86.13     | 64.33-95.27       | 4,209  | 4,157      | N/A        | N/A                     |
| Wikipedia Example | Easy       | MRV Backtracking       | Yes    | 9.23      | 8.02-11.10        | 52     | 0          | N/A        | N/A                     |
| Wikipedia Example | Easy       | MRV + Forward Checking | Yes    | 1.13      | 1.05-1.81         | 52     | 0          | N/A        | N/A                     |
| Wikipedia Example | Easy       | Logic Engine           | Yes    | 10.25     | 8.53-16.36        | N/A    | N/A        | 51         | Yes                     |
| Euler Grid 1      | Easy       | Basic Backtracking     | Yes    | 2.02      | 1.91-4.46         | 201    | 151        | N/A        | N/A                     |
| Euler Grid 1      | Easy       | MRV Backtracking       | Yes    | 11.02     | 5.12-12.85        | 50     | 0          | N/A        | N/A                     |
| Euler Grid 1      | Easy       | MRV + Forward Checking | Yes    | 1.06      | 0.67-1.69         | 50     | 0          | N/A        | N/A                     |
| Euler Grid 1      | Easy       | Logic Engine           | Yes    | 10.18     | 7.13-16.00        | N/A    | N/A        | 49         | Yes                     |
| Euler Grid 2      | Medium     | Basic Backtracking     | Yes    | 6.80      | 2.86-8.42         | 295    | 243        | N/A        | N/A                     |
| Euler Grid 2      | Medium     | MRV Backtracking       | Yes    | 12.54     | 9.40-14.41        | 57     | 5          | N/A        | N/A                     |
| Euler Grid 2      | Medium     | MRV + Forward Checking | Yes    | 1.12      | 0.80-3.23         | 56     | 5          | N/A        | N/A                     |
| Euler Grid 2      | Medium     | Logic Engine           | Yes    | 20.40     | 16.97-22.99       | N/A    | N/A        | 51         | Yes                     |
| Euler Grid 3      | Medium     | Basic Backtracking     | Yes    | 584.85    | 524.02-682.04     | 19,023 | 18,969     | N/A        | N/A                     |
| Euler Grid 3      | Medium     | MRV Backtracking       | Yes    | 22.13     | 19.67-46.25       | 117    | 63         | N/A        | N/A                     |
| Euler Grid 3      | Medium     | MRV + Forward Checking | Yes    | 2.13      | 1.46-3.21         | 111    | 63         | N/A        | N/A                     |
| Euler Grid 3      | Medium     | Logic Engine           | Yes    | 34.18     | 28.45-52.78       | N/A    | N/A        | 53         | Yes                     |
| Euler Grid 6      | Hard       | Basic Backtracking     | Yes    | 2,127.84  | 1,976.67-2,425.31 | 78,212 | 78,154     | N/A        | N/A                     |
| Euler Grid 6      | Hard       | MRV Backtracking       | Yes    | 107.14    | 86.99-119.49      | 361    | 303        | N/A        | N/A                     |
| Euler Grid 6      | Hard       | MRV + Forward Checking | Yes    | 8.53      | 5.53-12.67        | 328    | 303        | N/A        | N/A                     |
| Euler Grid 6      | Hard       | Logic Engine           | No     | 20.54     | 11.47-22.86       | N/A    | N/A        | 13         | No                      |
| Arto Inkala       | Hard       | Basic Backtracking     | Yes    | 1,369.99  | 1,174.84-1,498.46 | 49,559 | 49,498     | N/A        | N/A                     |
| Arto Inkala       | Hard       | MRV Backtracking       | Yes    | 3,386.45  | 2,791.08-3,662.65 | 10,102 | 10,041     | N/A        | N/A                     |
| Arto Inkala       | Hard       | MRV + Forward Checking | Yes    | 250.15    | 217.91-267.32     | 9,180  | 10,041     | N/A        | N/A                     |
| Arto Inkala       | Hard       | Logic Engine           | No     | 1.69      | 0.85-3.00         | N/A    | N/A        | 0          | No                      |

The search solvers each solved 6 of 6 puzzles. The logic engine solved 4 of 6.

### What the measurements show

- **Among the three search solvers, MRV + Forward Checking had the lowest median solving time on all six puzzles.** The logic engine solved only four puzzles, so its times on the other two are not comparable solving times.
- **Fewer nodes did not always mean less time.** MRV explored fewer nodes than
  Basic Backtracking on all six puzzles, but was slower on three of them (Euler
  Grid 1, Euler Grid 2 and Arto Inkala).
- **The logic engine never guesses**, so it could not finish the Hard puzzles.

### Why (from the design of the algorithms)

- MRV recalculates the candidates of every empty cell at each node, so each node
  costs more. This pays off only when it avoids enough nodes.
- Forward Checking updates only the cells affected by a move. It makes the same
  choices as MRV, so the backtracks match, but skips states that are dead ends.
- Basic Backtracking depends heavily on where the given numbers are, because it
  always fills cells in reading order.

### Limits of this evaluation

Six puzzles are too few to say that one algorithm is always the fastest. Times
of a few milliseconds vary a lot between runs, so small differences between them
mean little.

## Team

| Name | Student ID |
|---|---|
| Javeria Ramzan | F2024376064 |
| Malaika Ramzan | F2024376327 |
| Meer Haseeb | F2024376350 |

Introduction to Artificial Intelligence, 5th Semester, School of Artificial
Intelligence, University of Management and Technology (UMT), Lahore.
