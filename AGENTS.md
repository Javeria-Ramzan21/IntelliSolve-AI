# Guide for AI Coding Agents

This file is for any AI assistant working on IntelliSolve. People should start
with [README.md](README.md).

## Project context

IntelliSolve is a university AI project (UMT, Introduction to Artificial
Intelligence). It solves Sudoku puzzles, explains logical hints and compares
algorithms. Three students must be able to explain every line in an individual
viva, so **clear code matters more than clever code**.

## Repository structure

| Path | Contents | May import from |
|---|---|---|
| `core/` | Rules, candidates, validation, metrics | `core` only |
| `algorithms/` | Three search solvers, logic engine, solution counter | `core` |
| `data/` | Six sample puzzles (no logic) | nothing |
| `evaluation/` | Benchmark, difficulty labels, summaries, charts | `core`, `algorithms`, `data` |
| `ui/`, `app.py` | Streamlit screens | everything above |
| `tests/` | Pytest tests | everything |

Never import `ui` or `streamlit` from the other packages.

## Commands (Windows PowerShell)

```powershell
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m streamlit run app.py
.\.venv\Scripts\python.exe -m evaluation.benchmark
```

Always use the `.venv` path. On the original development computer, plain `python`
starts a different installation that has no `pip`.

## Coding conventions

- A grid is a list of 9 lists of 9 integers, and `0` means empty.
- Rows and columns count from 0 in code and from 1 in messages to the user.
- Public functions never change the puzzle they are given. The solvers search on a
  copy; only their internal functions change that copy and its domains.
- Modules and public functions have a short docstring in plain English. Names that
  explain themselves, such as `main()`, do not need one.
- Comments explain why, not what.
- Give settings names (`TIME_LIMIT`) instead of repeating numbers in the code.

## Rules that must stay true

1. The three solvers keep separate search functions. Do not merge them.
2. All solvers count in the same way: a **node** is one search state entered, and
   a **backtrack** is one assignment undone.
3. Running out of time means **unknown**. Never report it as unsolvable or solved.
4. A stuck logic engine is not proof that a puzzle has no solution.
5. A hint is shown only after a search confirms that the grid has a solution.
6. Every displayed measurement comes from a real run. Never write one by hand.
7. Every sample puzzle has exactly one solution and a label that matches
   `evaluation/difficulty.py`.

## Working instructions

- Add or update tests with every change, and run the full suite before finishing.
- Do not delete or weaken a test to make it pass.
- If the benchmark is saved again, regenerate the charts and update the table in
  `README.md`. A test compares the README with the saved results.
- Add a truthful entry to `AI_USAGE.md` for AI-assisted work.
- Do not commit or push unless a team member asks. Never invent authorship.
- Do not add paid services, API keys or unnecessary dependencies.
