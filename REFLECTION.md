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

## Personal reflections


### Javeria Ramzan

I contributed to the development and organization of IntelliSolve-AI, a Sudoku solver based on Constraint Satisfaction Problems (CSP). My work included understanding the project architecture, CSP constraints, candidate generation, validation, and coordinating the development process. One of the most challenging concepts was understanding how constraints and search algorithms work together to solve Sudoku puzzles efficiently. AI tools helped me understand unfamiliar concepts, review code, generate test ideas, and improve project documentation. However, I learned that AI-generated suggestions are not always correct and must be verified through code review and testing. Developing this project improved my Python programming, debugging, Git, and problem-solving skills. In future projects, I would plan team responsibilities and testing milestones earlier.


### Malaika Ramzan

I contributed to IntelliSolve-AI by working on the logic-solving features, hints, interface testing, and related improvements. I learned how Naked Singles and Hidden Singles can be used to solve Sudoku puzzles through logical deductions instead of guessing. One of the most challenging parts was understanding how the logic engine identifies valid deductions and how hints should behave when a puzzle cannot be solved. AI tools helped me understand the implementation, explore possible test cases, and improve explanations. I also learned that AI-generated code and suggestions need to be tested rather than accepted without verification. This project improved my understanding of Python, software testing, and the relationship between algorithms and user interfaces. In future projects, I would spend more time planning edge-case tests before implementation.

### Meer Haseeb

I contributed to IntelliSolve-AI by focusing on the search algorithms, algorithm comparison, performance evaluation, and related project improvements. I developed a better understanding of how Backtracking, Minimum Remaining Values (MRV), and Forward Checking affect the efficiency of a CSP solver. One of the most challenging concepts was interpreting performance results because an algorithm that explores fewer nodes does not necessarily run faster. AI tools helped me understand algorithm behavior, review implementation ideas, and organize technical explanations. However, I learned that benchmark results and generated suggestions must be independently verified through actual execution. Working on this project improved my understanding of search strategies, performance analysis, testing, and collaborative software development. In future projects, I would document experiments and individual contributions more consistently throughout development.
