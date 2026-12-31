# Testing Evidence

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m pytest tests/test_logic.py -v
```

The first command runs everything and takes one to two minutes. The second runs one
file.

## Result

Recorded on 31 December 2026 with Python 3.13.13 on Windows 10:

**299 passed, 0 failed.**

| File | Tests | What it checks |
|---|---|---|
| `test_setup.py` | 11 | Python version, libraries and folders |
| `test_constraints.py` | 18 | Row, column and box rules |
| `test_candidates.py` | 9 | Possible numbers for each cell |
| `test_validator.py` | 20 | Puzzle checks and messages |
| `test_metrics.py` | 4 | Counters and stopwatch |
| `test_backtracking.py` | 3 | Basic Backtracking |
| `test_mrv.py` | 5 | MRV cell selection |
| `test_forward_checking.py` | 14 | Domain updates and undoing them |
| `test_edge_cases.py` | 27 | Nine cases, each on all three search solvers |
| `test_logic.py` | 24 | Rules, explanations, hints and forward chaining |
| `test_puzzles.py` | 36 | Sample puzzles, unique solutions, difficulty labels |
| `test_benchmark.py` | 14 | Benchmark of all four algorithms, and its command |
| `test_charts.py` | 6 | Saved results, report charts and their command |
| `test_comparison.py` | 18 | Comparison page, its summary and CSV download |
| `test_puzzle_file.py` | 17 | Saving and opening puzzle files |
| `test_ui.py` | 73 | Dashboard, solver page, candidates and hint panel |
| **Total** | **299** | |

## Required cases

| Case | Where it is tested |
|---|---|
| Correct solution, for every algorithm | `test_edge_cases.py` |
| Invalid row, column and box; duplicates | `test_validator.py` |
| Invalid values, such as 10, -1, letters | `test_validator.py`, `test_ui.py` |
| Unsolvable puzzle | `test_edge_cases.py`, `test_puzzles.py`, `test_ui.py` |
| Already completed puzzle | `test_edge_cases.py` |
| Several solutions | `test_puzzles.py`, `test_ui.py` |
| Empty puzzle | `test_edge_cases.py` |
| Given numbers are preserved | `test_edge_cases.py`, `test_validator.py` |
| Time limit | `test_edge_cases.py`, `test_ui.py` |
| Wrong puzzle file | `test_puzzle_file.py` |
| Wrong command | `test_benchmark.py`, `test_charts.py` |

## Sample input and output

Wikipedia Example, solved with MRV + Forward Checking (0 means empty):

```
Input        Output
530070000    534678912
600195000    672195348
098000060    198342567
800060003    859761423
400803001    426853791
700020006    713924856
060000280    961537284
000419005    287419635
000080079    345286179

Status: Solved   Nodes: 52   Backtracks: 0
```

A hint for the same puzzle:

```
Place 5 at row 5, column 5 (Naked Single).
- If a cell has exactly one candidate, then it must contain that number.
- Row 5 contains: 1, 3, 4, 8.
- Column 5 contains: 1, 2, 6, 7, 8, 9.
- Box 5 contains: 2, 3, 6, 8.
- Together they rule out 1, 2, 3, 4, 6, 7, 8, 9.
- Only 5 is left for row 5, column 5.
```

An invalid puzzle (5 typed at row 1, column 3):

```
The number 5 appears 2 times in row 1 (row 1, column 1; row 1, column 3).
The number 5 appears 2 times in box 1 (row 1, column 1; row 1, column 3).
```

## Other checks

- **Can the tests fail?** During development, deliberate mistakes were made in
  temporary copies of the code. The tests detected every one that was tried. Ten of them were made in the
  features added last.
- **Fresh installation:** The repository was cloned into an empty folder on the same
  computer. A new Python 3.13 environment was created there and filled from
  `requirements.txt`. `pip check` found no problems, and all 299 tests passed. It has
  not been tested on a second computer yet.
- **Real browser:** Every demonstration step, Apply hint, the colours, the candidates,
  the unfinished grid and the comparison of all puzzles were checked in Chrome.
  Opening and downloading files was tested only with Streamlit's test tool.
- **GitHub:** `.github/workflows/tests.yml` runs the tests for every pull request. Its
  steps were tried on our laptop. The first run on GitHub happens after a push.

## Limits of the tests

- They cannot judge colours or layout.
- They compare counts exactly, but not times, because times change in every run.
