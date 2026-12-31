# AI Usage Log

This file records how AI assistance was used. It is updated in each phase and
lists only work that actually happened.

**Assistant:** Claude (model: Claude Opus 5.6), used through Claude Code in VS Code.

## Planning

- **Prompts (summarised):** The team supplied the full project requirements and
  asked for an architecture and roadmap to review before any code was written.
- **AI contribution:** Claude checked that the repository was empty and proposed
  the architecture, folder structure and eight-phase roadmap.
- **Human decision:** The plan was reviewed and approved, including three
  additions suggested by Claude: Hidden Singles, `evaluation/` and `docs/`.

## Phase 1: Setup (31 December 2026)

- **Prompt (summarised):** Set up the project with Python 3.13, create only the
  Phase 1 files, and do not write algorithms or interface code.
- **AI contribution:** Claude created the virtual environment, installed the
  dependencies, and wrote the setup files, starter documentation and setup tests.
- **Problem found:** The default `python` command pointed to an MSYS2
  installation without `pip`. The environment was created with `py -3.13` instead.
- **Verification:** Claude ran `pip check` and the tests in `tests/test_setup.py`.
  These check the environment only, not any Sudoku features.

## Phase 2: CSP core (31 December 2026)

- **Human verification of Phase 1:** Before approving Phase 2, the setup checks
  were run on the project computer: `pip check` was clean and 11 tests passed.
- **Prompt (summarised):** Implement constraints, candidate generation and
  validation with meaningful tests, explained for beginners. Do not start Phase 3.
- **AI contribution:** Claude wrote `constraints.py`, `candidates.py`,
  `validator.py` and `metrics.py` in `core/`, one test file for each, and the
  shared example grids in `tests/conftest.py`.
- **Verification:** Claude ran the full test suite: 61 passed (11 setup tests
  and 50 new ones). No test failed on the first run, so no corrections were
  needed. Claude also broke the row, column, box and duplicate checks one at a
  time in temporary copies to confirm that the tests detect such mistakes.
- **Known limitation:** Validation finds duplicates and cells where no number
  fits. It cannot prove that a puzzle has a solution; that needs a search.

## Phase 3: Search (31 December 2026)

- **Prompt (summarised):** Phase 2 approved; implement Phase 3 (Search) only.
- **AI contribution:** Claude wrote the three solvers and `common.py` in
  `algorithms/`, added a time limit to `core/metrics.py`, and wrote four test files.
- **Correction to AI-generated code:** The first version passed its tests, but
  MRV took about 17 seconds on the hard test puzzle. Claude's Phase 2 version of
  `get_candidates()` scanned the grid again for each of the nine numbers. It was
  rewritten to collect the used numbers once, which cut the time to about 4
  seconds. A new test confirms that both methods give the same candidates.
- **Verification:** All 111 tests passed, run in three groups. Claude also made
  deliberate mistakes in temporary copies of the solvers to check that the tests
  detect them.
- **Not done yet:** The formal comparison of the solvers belongs to Phase 5.
  Timings seen in this phase were single runs.

## Phase 4: Logic (31 December 2026)

- **Prompt (summarised):** Phase 3 approved; implement Phase 4 (Logic) only.
- **AI contribution:** Claude wrote `algorithms/logic_engine.py` (Naked Singles,
  Hidden Singles, candidate elimination, explanations, hints and forward
  chaining) and `tests/test_logic.py`. It also moved a small text helper from
  `core/validator.py` to `core/constraints.py` so that both files can use it.
- **Verification:** All 135 tests passed, run in four groups. One test removes
  random numbers from a finished grid 30 times and checks that every deduction
  matches the original. Claude also made deliberate mistakes in temporary copies
  to check that the tests detect them.
- **Known limitation:** Hints assume that the numbers already entered are
  correct. A wrong number that breaks no visible rule can lead to a wrong hint.

## Phase 5: Data and evaluation (31 December 2026)

- **Prompt (summarised):** Add six verified puzzles, a solution counter, a
  measurable difficulty classification, a benchmark of all four approaches,
  tests and documentation. Do not start the interface.
- **AI contribution:** Claude wrote `data/puzzles.py`,
  `algorithms/solution_counter.py`, `evaluation/difficulty.py`,
  `evaluation/benchmark.py`, `tests/test_puzzles.py` and `tests/test_benchmark.py`.
- **Puzzle selection:** Claude supplied 13 published puzzles from memory and
  measured each one. The six were chosen from those results. Their validity,
  uniqueness and labels were checked by program, but their sources were not
  checked online. The team should confirm the sources before citing them.
- **Change to existing code:** `solve_with_logic()` now also reports its own
  running time, so that it is timed in the same way as the search solvers. Its
  reasoning did not change.
- **Corrections:** A confusing test helper was replaced by a simple fixed
  example. The first benchmark run may have overlapped with other checks, so it
  was discarded and repeated with nothing else running.
- **Verification:** All 180 tests passed, run in three groups. Claude also made
  four deliberate mistakes in temporary copies, and the tests caught all four.

## Phase 6: Solver interface (31 December 2026)

- **Prompt (summarised):** Correct the puzzle-source comment, then build the
  Streamlit dashboard, input grid, validation, solve controls and result
  messages, reusing the existing modules. Do not start the hint or comparison
  screens.
- **AI contribution:** Claude wrote `app.py`, `ui/styles.py`, `ui/dashboard.py`,
  `ui/sudoku_grid.py`, `ui/solver_page.py`, `.streamlit/config.toml` and
  `tests/test_ui.py`, and generated `assets/logo.png` with a short script.
- **Corrections to AI-generated work:** One new test failed because it looked
  for the page title in the wrong place; the test was fixed. Screenshots of the
  running app then showed faults that the tests could not detect: missing lines
  in the input grid, measurements placed too low on the page, and a time value
  that was cut off. All three were fixed.
- **Verification:** All 209 tests passed, run in three groups. Claude also ran
  the app in a real browser and checked screenshots of the home page, a solved
  puzzle, an invalid puzzle and a narrow window.

### Phase 6 addition: Logic Engine on the solver page

- **Human review:** The solver page offered only the three search algorithms.
  The user noticed this and asked for the Logic Engine to be added.
- **AI contribution:** Claude added it to `ui/solver_page.py`, reusing
  `solve_with_logic()`, and added nine test cases to `tests/test_ui.py`. When
  the engine gets stuck, the page says so and does not call the puzzle unsolvable.
- **Verification:** All 218 tests passed, run in three groups. Claude also
  checked browser screenshots of the engine solving an Easy puzzle and getting
  stuck on a Hard one, and of a search algorithm then solving the Hard one.

## Phase 7: Hints and comparison interface (31 December 2026)

- **Prompt (summarised):** Add a Hint button with an explanation and a
  highlighted cell, and a page that compares all four algorithms on one puzzle,
  reusing the existing modules. Do not start Phase 8.
- **AI contribution:** Claude wrote `ui/hints.py`, `ui/comparison.py`,
  `evaluation/summary.py` and `tests/test_comparison.py`, added hint tests to
  `tests/test_ui.py`, and connected the new parts to the existing pages.
- **Earlier limitation addressed:** The logic engine trusts the numbers on the
  grid, so a wrong number could cause a wrong hint. The page now uses the
  solution counter to check the grid before it shows a hint.
- **Change to existing code:** A private function in `evaluation/benchmark.py`
  was renamed to `format_value()` so that the new page could reuse it. The
  solvers, logic engine and `core/` were not changed.
- **Verification:** All 240 tests passed in one full run. Claude also ran the app
  in a real browser and checked screenshots of all three pages, and made
  deliberate mistakes in temporary copies to check that the tests detect them.

### Phase 7 correction: hints when the check times out

- **Human review:** The user found a mistake in Claude's code. If the solution
  check ran out of time, the page treated the grid as solvable and showed the
  hint anyway. A timeout means that the answer is unknown.
- **Correction:** `ui/hints.py` now separates three outcomes: solvable,
  unsolvable and unknown. A hint is shown only when a solution is confirmed.
- **Verification:** Six test cases were added, and all 246 tests passed. Putting
  the old mistake back in a temporary copy made the new tests fail, as expected.

## Phase 8: Documentation and viva (31 December 2026)

- **Prompt (summarised):** Phase 7 approved; complete Phase 8 only.
- **AI contribution:** Claude wrote `AGENTS.md`, `CLAUDE.md`, `DECISIONS.md`,
  `FLOW.md`, `CONTRIBUTING.md`, the files in `docs/`, and the factual part of
  `REFLECTION.md`. It extended `README.md`, added a `--save` option to the
  benchmark, and wrote `evaluation/charts.py` with `tests/test_charts.py`.
- **Sources checked:** All six puzzle grids were compared with public pages:
  Wikipedia, Project Euler and SudokuWiki. All six match.
- **Verification:** All 250 tests passed, run in three groups. A fresh
  installation in an empty folder also worked (246 tests existed at that time).
  Links, file names, function names and diagrams in the documents were checked.
- **Not done by AI:** The personal reflections. Each member must write their own.

### Phase 8 review: documentation accuracy

- **Human review:** The user asked for a check of every document, puzzle source,
  demonstration step and the clean installation.
- **Corrections:** The demo now replaces the 3 in row 1, column 2, and explains
  that it needs a double-click. Two inexact statements in `AGENTS.md` and two in
  `DECISIONS.md` were corrected. `CONTRIBUTING.md` now says clearly that it
  describes a plan and not completed work.
- **Verification:** Every demo step was performed in the running app with mouse
  and keyboard events. All six puzzle grids were compared with their sources
  again, all 81 cells each. The installation was repeated in a new copy, where all
  250 tests passed.

## Planned improvements (31 December 2026)

- **Prompt (summarised):** The team approved a list of improvements and asked Claude
  to implement, test and commit them without further approval, because of a deadline.
- **Human contribution:** The team chose the scope, set the rules and decided which
  ideas to leave out. The team still has to review the code.
- **AI contribution:** Claude proposed the list, and wrote the code, tests and
  documentation of every task below.

| Task | What Claude did |
|---|---|
| J1 | Rewrote `CONTRIBUTING.md` for a team that shares one laptop |
| M1 | Wrote tests for messages that no test covered: wrong solver answer, unsolvable comparison, equal node counts |
| H1 | Made the benchmark command explain an invalid number of repeats, with tests |
| H2 | Made the chart command say how to create missing results, with tests |
| H3 | Wrote the GitHub Actions file that runs the tests. It has not run on GitHub before the first push |
| J2 | Added a message for when the check for other solutions runs out of time, with tests |
| M2 | Added the Apply hint button, which refuses to act if the grid has changed, with tests |
| M3 | Added a table of the Logic Engine's steps, with tests that follow the steps by hand |
| M4 | Added a switch that shows the unfinished grid when logic gets stuck, with tests |
| J3 | Gave numbers typed into a loaded puzzle their own colour, with tests |
| J4 | Added a switch that shows the candidates of every empty cell, with tests |
| J5 | Wrote the code that saves a puzzle to a text file and opens it again, with tests |
| H4 | Added a CSV download of the comparison table, with tests |
| H5 | Added a comparison of all six sample puzzles at once, with tests |
| M5 | Updated the test evidence, the other documents and the screenshots |

- **Verification:** The full test suite was run before each group of commits. All 299
  tests passed, also in a fresh clone. Ten deliberate mistakes in temporary copies
  were all detected. A check in Chrome found a cut-off table column, which was fixed.
- **Not changed:** The solvers, the logic rules, the saved benchmark results and
  `REFLECTION.md`.

## Limitations of AI assistance

- AI-generated code and explanations can be wrong, so they must be tested and
  reviewed by the team.
- The team must understand the code well enough to explain it without AI help.
