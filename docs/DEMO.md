# Demonstration Plan (2–3 minutes)

## Before you start

1. Close heavy programs.
2. Start the app: `.\.venv\Scripts\python.exe -m streamlit run app.py`
3. Practise once with a stopwatch.
4. Keep the screenshots in `docs/images/` open as a backup.

## Script

| Time | Do | Say |
|---|---|---|
| 0:00 | Show **Home** | "Sudoku is a small example of a real problem: choosing values that must obey rules, as in timetables and scheduling. We solve it with constraints, search and logic." |
| 0:20 | **Start Solving** → **Load puzzle** (Wikipedia Example) | "Each empty cell is a variable. Its possible numbers are its domain." |
| 0:35 | **Double-click** the 3 in row 1, column 2, type `5` and press Enter | "Now 5 appears twice in row 1 and in box 1. The validator finds both broken constraints and marks the cells." |
| 0:50 | **Load puzzle** again, which restores the 3 → **Hint** | "Only 5 fits in the centre cell. This explanation is made from the numbers on the grid." |
| 1:05 | Choose **MRV + Forward Checking** → **Solve** | "52 nodes and no backtracks. Dark numbers were given, teal ones were found." |
| 1:20 | Type `2` in row 4, column 2, press Enter → **Hint** | "No rule is broken, but a search proves that the grid has no solution, so the app refuses to give a hint." |
| 1:45 | **Compare Algorithms** → Euler Grid 6, **1** run → **Run comparison** | While it runs: "All four algorithms get the same puzzle." |
| 2:00 | Show the table and charts | "The baseline explored 78,212 nodes and Forward Checking 328. The Logic Engine got stuck after 13 deductions. That does not mean the puzzle is impossible." |
| 2:30 | Finish | "Constraints describe the problem, search guarantees an answer if there is enough time, and logic explains it." |

**Why double-click?** Each cell holds one digit. A single click does not select the 3,
so typing 5 has no effect. Row 4, column 2 is empty, so one click is enough there.

**Two different mistakes.** The 5 breaks a visible rule, so the validator finds it. The
2 breaks no rule, so only a search can prove that the grid has no solution.

The comparison took about 8 seconds on our test computer. Avoid Arto Inkala with 3
runs in a live demo, because it can take much longer.

## If the instructor asks for something new

- **Fresh input:** press **Clear grid** and type any puzzle.
- **Several solutions:** clear the grid and press **Solve**. The app says that this
  is one of several solutions.
- **Domains:** turn on **Show candidates** to show every cell's possible numbers.
- **Logic step by step:** load **Euler Grid 6**, choose **Logic Engine** and press
  **Solve**. Then open **Show every step in order**.
- **More evidence:** compare **All sample puzzles** with 1 run. It took about 13
  seconds in our browser test.
- **No logical move:** load **Arto Inkala** and press **Hint**.
- **Proof of testing:** run `.\.venv\Scripts\python.exe -m pytest -v`. It takes one
  to two minutes.

## If something goes wrong

| Problem | Solution |
|---|---|
| The page does not open | Open http://localhost:8501 yourself |
| "Port is already in use" | Add `--server.port 8502` to the command |
| "No module named streamlit" | Use the full `.venv` path, not plain `python` |
| The page looks frozen | Wait for the spinner, then refresh. Refreshing clears the puzzle |
