# Contributing

## Planned team responsibilities

This is a **plan, not a record of completed work**. The team must update it to show
what each member actually did.

| Member | Planned responsibility | Files to know best |
|---|---|---|
| Javeria Ramzan | Architecture, CSP, validation, integration | `core/`, `app.py`, `ui/solver_page.py` |
| Malaika Ramzan | Logic engine, hints, candidate elimination, testing | `algorithms/logic_engine.py`, `ui/hints.py`, `tests/` |
| Meer Haseeb | Search algorithms, comparison, charts, GitHub organisation | `algorithms/*solver*`, `evaluation/`, `ui/comparison.py` |

Everyone reviews the whole project and must be able to explain all of it.

## Current state (31 December 2026)

The code was developed with Claude on one computer, as recorded in
[AI_USAGE.md](AI_USAGE.md). Phases 1 to 7 are in one local commit, so the Git
history does not show separate contributions so far. Later commits must not suggest
otherwise: do not rewrite history or change dates, and do not commit in another
member's name.

## How each member contributes

1. Accept the repository invitation with your own GitHub account.
2. Set your own name and the email of your GitHub account:

   ```powershell
   git config user.name "Your Name"
   git config user.email "your-github-email"
   ```

   GitHub's private "noreply" address (Settings → Emails) keeps your real email out
   of the public history.

3. Install the project (see [README.md](README.md)) and run all tests.
4. Choose an issue and create a branch, for example `git switch -c add-naked-pairs`.
5. Make the change yourself, add tests, and run the full suite.
6. Commit with a clear message, push the branch and open a pull request.
7. Another member reads the change, asks questions and approves it.
8. Record any AI help in `AI_USAGE.md`.

Good message: `Add Naked Pairs rule to the logic engine`. Poor message: `update`.

## Development plan: 22 milestones

Tick a milestone only when it is merged. Milestones 3 to 22 are real improvements
that do not exist yet, done on each member's own account.

| Done | # | Milestone | Suggested owner |
|---|---|---|---|
| Committed locally | 1 | Working project through Phase 7 | Javeria |
| | 2 | Documentation, report charts and viva notes (Phase 8) | Javeria |
| | 3 | Fix problems found while installing on a second computer | Javeria |
| | 4 | Show given numbers and typed numbers in different colours | Javeria |
| | 5 | Block letters while typing in the grid | Javeria |
| | 6 | Show the candidates of each empty cell | Javeria |
| | 7 | Save and reopen a puzzle as a file | Javeria |
| | 8 | Add an "Apply hint" button | Malaika |
| | 9 | Add a Naked Pairs rule with an explanation | Malaika |
| | 10 | Add tests for Naked Pairs, including grids where it must not apply | Malaika |
| | 11 | Check how Naked Pairs changes the difficulty labels, and document it | Malaika |
| | 12 | Show every step of the Logic Engine as a list | Malaika |
| | 13 | Show the partly filled grid when the Logic Engine gets stuck | Malaika |
| | 14 | Add the Least Constraining Value heuristic as a new solver | Haseeb |
| | 15 | Add the new solver to the benchmark and comparison page | Haseeb |
| | 16 | Run the benchmark on a second computer and discuss the differences | Haseeb |
| | 17 | Add two more verified sample puzzles | Haseeb |
| | 18 | Compare all sample puzzles at once on the comparison page | Haseeb |
| | 19 | Download the comparison results as a CSV file | Haseeb |
| | 20 | Run the tests automatically on GitHub for every pull request | Haseeb |
| | 21 | Let a classmate try the app, and fix the main problem they find | Everyone |
| | 22 | Write the personal sections of `REFLECTION.md` | Everyone |

A milestone can need more than one commit. Do not split one change only to raise the
number. If the plan gives fewer than 20 honest commits, choose more improvements.
