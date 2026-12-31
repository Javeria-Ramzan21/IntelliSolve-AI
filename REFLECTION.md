# Reflection

The first part is based on the development record in [AI_USAGE.md](AI_USAGE.md).
The personal part must be written by the team: it cannot be written truthfully by
an AI assistant.

## Technical challenges and solutions

| Challenge | What we learned from it |
|---|---|
| The default `python` command had no `pip` | Always create the environment with a known Python version |
| MRV first took about 17 seconds on a hard puzzle | Correct code can still be slow. Collecting used numbers once cut it to about 4 seconds |
| MRV explored fewer nodes than the baseline but was sometimes slower | The number of steps and the cost of each step both matter |
| Interface tests passed while grid lines were missing on screen | Tests must be combined with looking at the real program |
| A wrong number that broke no rule could produce a wrong hint | Logic is only as good as the facts it starts from |
| A timeout was first treated as "the puzzle is fine" | Unknown is a separate answer, not a yes. A team review found this mistake |

## Limitations

- The logic engine knows only two rules, so it cannot finish Hard puzzles.
- Six puzzles are too few for general conclusions about speed.
- The difficulty labels are our own definition.
- Only 9×9 Sudoku is supported.
- Letters typed into the grid are reported, but not blocked.

## Future improvements

- More logic rules, such as Naked Pairs.
- A larger, independent set of puzzles for the benchmark.
- Constraint propagation with AC-3 as a further comparison.
- Reading a puzzle from a photo.

## Personal reflections (to be written by each member)

Write 5 to 10 honest sentences each. These questions may help:

1. Which part did you work on, and what exactly did you do?
2. What was the hardest thing to understand, and how did you understand it?
3. Where was the AI assistant helpful, and where was it wrong?
4. What would you do differently next time?

### Javeria Ramzan

*Not written yet.*

### Malaika Ramzan

*Not written yet.*

### Meer Haseeb

*Not written yet.*
