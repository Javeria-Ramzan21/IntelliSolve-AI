# System Flow

GitHub displays the diagrams below automatically. In VS Code, a Mermaid preview
extension may be needed.

## 1. System architecture

Each layer uses only the layers below it.

```mermaid
flowchart TD
    User([User]) --> App["app.py<br/>navigation"]
    App --> UI["ui/<br/>dashboard, solver page, hints,<br/>puzzle files, comparison"]
    UI --> Eval["evaluation/<br/>benchmark, summary"]
    UI --> Alg["algorithms/<br/>three solvers, logic engine, solution counter"]
    UI --> Core["core/<br/>constraints, candidates, validator, metrics"]
    UI --> Data[("data/<br/>six puzzles")]
    Eval --> Alg
    Eval --> Data
    Eval --> Core
    Alg --> Core
```

## 2. From input to output

```mermaid
flowchart TD
    A[User loads or types a puzzle] --> B{"validate_puzzle:<br/>any problem?"}
    B -- Yes --> C[Show messages and<br/>mark cells red]
    C --> A
    B -- No --> D{Which button?}
    D -- Hint --> H[Hint process, section 4]
    D -- Solve --> E{Which algorithm?}
    E -- Search solver --> F[Search process, section 3]
    E -- Logic Engine --> L[Apply rules until none works]
    L --> M{Grid full?}
    M -- Yes --> R
    M -- No --> N[Say that the rules were not enough,<br/>offer the unfinished grid]
    F --> G{Result?}
    G -- Solved --> R[Check the answer again,<br/>then show grid and measurements]
    G -- Unsolvable --> P[Say that no solution exists]
    G -- Limit reached --> Q[Say that the answer is unknown]
```

| Step | Function | File |
|---|---|---|
| Read the grid | `show_input_grid()` | `ui/sudoku_grid.py` |
| Validate | `validate_puzzle()` | `core/validator.py` |
| Generate candidates | `get_candidates()` | `core/candidates.py` |
| Run and time a search | `run_search()` | `algorithms/common.py` |
| Check the answer | `is_solved()`, `preserves_givens()` | `core/validator.py` |
| Save or open a file | `puzzle_to_text()`, `text_to_puzzle()` | `ui/puzzle_file.py` |
| Show the result | `_show_search_outcome()`, `_show_logic_outcome()` | `ui/solver_page.py` |

## 3. Search and backtracking

```mermaid
flowchart TD
    A[Enter a search state:<br/>nodes + 1] --> B{Any empty cell?}
    B -- No --> S([Solved])
    B -- Yes --> C["Choose a cell<br/>Basic: first empty cell<br/>MRV: fewest candidates"]
    C --> D{Another number to try?}
    D -- No --> X([Dead end: return to<br/>the previous state])
    D -- Yes --> E[Place the number]
    E --> F{"Forward Checking only:<br/>does a neighbour have<br/>no candidates left?"}
    F -- Yes --> U[Undo the number:<br/>backtracks + 1]
    F -- No --> G[Solve the rest:<br/>same steps again]
    G -- Solved --> S
    G -- Dead end --> U
    U --> D
```

Basic Backtracking and MRV skip the Forward Checking question. If the first state
runs out of numbers to try, the puzzle has no solution.

## 4. Hint generation

```mermaid
flowchart TD
    A[Hint pressed] --> B{Already solved, or a number<br/>has no place left?}
    B -- Yes --> C[Say so]
    B -- No --> D{Naked Single?}
    D -- Yes --> G
    D -- No --> E{Hidden Single?}
    E -- No --> F[Say that neither rule applies]
    E -- Yes --> G{Does a search find<br/>a solution?}
    G -- Yes --> H[Show the number, highlight<br/>the cell, explain why]
    H --> K["Apply hint (optional):<br/>place the number"]
    G -- No --> I[Say that a number<br/>on the grid is wrong]
    G -- Time ran out --> J[Say that it could<br/>not be verified]
```

## 5. Performance measurement

1. `run_benchmark()` gives the same puzzle to all four algorithms.
2. `SearchMetrics` times only the solving, using `time.perf_counter()`.
3. The runs are repeated in rounds, and the median time is kept.
4. Every answer is checked before it counts as solved.
5. `explain_results()` turns the measured rows into sentences.
