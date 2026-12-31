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

The working project and its documentation are published on the `main` branch at
<https://github.com/Javeria-Ramzan21/IntelliSolve-AI>. Commit `0ea3ac5` is the
complete, tested version that later work builds on.

The code was developed with Claude on one laptop, as recorded in
[AI_USAGE.md](AI_USAGE.md). The first four commits all carry Javeria's name, so the
Git history does not show separate contributions so far. Do not rewrite history,
change commit dates or commit in another member's name.

Because time was short, the team asked Claude to implement the tasks in the
[contribution plan](#contribution-plan). Those commits are made from Javeria's Git
account and name Claude as co-author. They are **not** evidence of separate work by
the three members.

## Working on one laptop

We share one laptop, so each member has a separate project folder and Git identity.

| Member | Folder |
|---|---|
| Javeria | `IntelliSolve-AI` |
| Malaika | `IntelliSolve-Malaika` |
| Meer Haseeb | `IntelliSolve-Haseeb` |

### Set up once

1. Accept the repository invitation with your own GitHub account.
2. Malaika and Meer Haseeb each make their own copy. This example is for Malaika:

   ```powershell
   cd $HOME
   git clone https://YOUR-USERNAME@github.com/Javeria-Ramzan21/IntelliSolve-AI.git IntelliSolve-Malaika
   cd IntelliSolve-Malaika
   ```

3. Every member sets their own identity **inside their own folder**:

   ```powershell
   git config --local user.name "Your Name"
   git config --local user.email "your-github-email"
   ```

   Without this step, Git uses Javeria's name, which is the laptop's default.
   GitHub's private "noreply" address (Settings → Emails) keeps your real email out
   of the public history.

4. Install the project in that folder (see [README.md](README.md)) and run all tests.
5. Use your own browser profile, so that you stay signed in to your own GitHub account.

### For every task

Finish and merge one task before the next one starts, because many tasks change
the same files.

1. Start a branch from the newest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c short-task-name
   ```

2. Make the change yourself. Add or update tests if the code changes.
3. Run the full test suite. Every test must pass. If a screen changed, also check it
   in the running app.

   ```powershell
   .\.venv\Scripts\python.exe -m pytest -v
   ```

4. Record any AI help in [AI_USAGE.md](AI_USAGE.md).
5. Look at your changes, then commit only the files that belong to the task:

   ```powershell
   git diff
   git add FILE-NAMES
   git commit -m "Clear message"
   ```

6. Check that the commit shows your own name, then push the branch:

   ```powershell
   git log -1 --format="%an <%ae>"
   git push -u origin short-task-name
   ```

7. Open a pull request from your own GitHub account. Say what changed and how you
   tested it.
8. Another member reads the change, asks questions and approves it from their own
   account.
9. Merge with **Create a merge commit**, so that the original commit stays visible.

If two members really wrote a change together, add a `Co-authored-by:` line for the
second person. Never force-push. Undo a merged mistake with `git revert`.

Good message: `Add CSV download for comparison results`. Poor message: `update`.

## Contribution plan

"Done" means implemented by Claude and tested. The reviewer did not write the change:
they must read it, test it and be able to explain it.

| Done | Task | Change | Reviewer |
|---|---|---|---|
| Yes | J1 | Document the one-laptop workflow | Javeria |
| Yes | J2 | Tell the user when uniqueness could not be checked | Javeria |
| Yes | J3 | Show given numbers and typed numbers differently | Javeria |
| Yes | J4 | Show the candidates of each empty cell | Javeria |
| Yes | J5 | Save and reopen a puzzle as a file | Javeria |
| Yes | M1 | Test safety messages and unsolvable comparisons | Malaika |
| Yes | M2 | Add an "Apply hint" button | Malaika |
| Yes | M3 | Show every step of the Logic Engine as a list | Malaika |
| Yes | M4 | Show the partly filled grid when the Logic Engine gets stuck | Malaika |
| Yes | M5 | Update the testing evidence, after all code tasks | Malaika |
| Yes | H1 | Reject invalid benchmark repeat counts clearly | Meer Haseeb |
| Yes | H2 | Explain how to create missing benchmark results | Meer Haseeb |
| Yes | H3 | Run the tests automatically on GitHub | Meer Haseeb |
| Yes | H4 | Download the comparison results as a CSV file | Meer Haseeb |
| Yes | H5 | Compare all sample puzzles at once | Meer Haseeb |

Optional tasks, only if the team agrees later: a Locked Candidates rule, a Least
Constraining Value solver, and a test of the app by a classmate.

Do not split one change only to raise the number of commits.
