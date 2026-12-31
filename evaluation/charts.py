"""Draws the report charts from the saved benchmark results.

    .venv/Scripts/python.exe -m evaluation.benchmark --save
    .venv/Scripts/python.exe -m evaluation.charts

The charts are read from docs/benchmark_results.md, so they always show the
same numbers as the saved table. Only the three search solvers are drawn: the
logic engine explores no nodes and does not finish the Hard puzzles.
"""

from matplotlib.figure import Figure

from evaluation.benchmark import LOGIC_NAME, RESULTS_FILE

IMAGES = RESULTS_FILE.parent / "images"

# One colour and one shape each, so the chart also works in black and white.
COLOURS = ("#257de0", "#f47230", "#00b894")
SHAPES = ("o", "s", "D")
OFFSETS = (-0.2, 0.0, 0.2)  # Keeps equal values from hiding each other


def load_results(path=RESULTS_FILE):
    """Read the saved Markdown table into a list of dictionaries."""
    lines = [
        [cell.strip() for cell in line.strip().strip("|").split("|")]
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.startswith("|")
    ]
    headings, _divider, *rows = lines
    return [dict(zip(headings, row)) for row in rows]


def draw_chart(results, column, title, axis_label):
    """Return a dot chart of one column, with one line per puzzle.

    The scale is logarithmic: each step to the right is ten times more. On a
    normal scale the small values would be impossible to see.
    """
    searches = [row for row in results if row["Algorithm"] != LOGIC_NAME]
    puzzles = list(dict.fromkeys(row["Puzzle"] for row in searches))
    levels = {row["Puzzle"]: row["Difficulty"] for row in searches}
    algorithms = list(dict.fromkeys(row["Algorithm"] for row in searches))

    figure = Figure(figsize=(8, 4.2), layout="constrained")
    axes = figure.subplots()
    for name, colour, shape, offset in zip(algorithms, COLOURS, SHAPES, OFFSETS):
        values = [float(row[column].replace(",", ""))
                  for row in searches if row["Algorithm"] == name]
        heights = [position + offset for position in range(len(puzzles))]
        axes.plot(values, heights, shape, label=name, color=colour, markersize=8,
                  markeredgecolor="white", linestyle="none")

    axes.set_xscale("log")
    axes.xaxis.set_major_formatter("{x:,.0f}")
    axes.set_yticks(range(len(puzzles)), [f"{p} ({levels[p]})" for p in puzzles])
    axes.invert_yaxis()  # First puzzle on top
    axes.set_title(title, loc="left", fontweight="bold")
    axes.set_xlabel(axis_label)
    axes.grid(color="#E2E8F0")
    axes.set_axisbelow(True)
    axes.spines[["top", "right", "left"]].set_visible(False)
    axes.tick_params(length=0)
    figure.legend(loc="outside lower center", ncols=3, frameon=False)
    return figure


def main():
    if not RESULTS_FILE.exists():
        raise SystemExit(
            f"No saved results at {RESULTS_FILE}.\n"
            "Create them first: "
            ".venv/Scripts/python.exe -m evaluation.benchmark --save"
        )
    results = load_results(RESULTS_FILE)
    IMAGES.mkdir(parents=True, exist_ok=True)
    for column, title, axis_label, filename in (
        ("Median ms", "Median solving time",
         "Milliseconds, logarithmic scale (lower is better)", "chart_time.png"),
        ("Nodes", "Search nodes explored",
         "Nodes, logarithmic scale (fewer is better)", "chart_nodes.png"),
    ):
        draw_chart(results, column, title, axis_label).savefig(IMAGES / filename, dpi=150)
        print(f"Saved {IMAGES / filename}")


if __name__ == "__main__":
    main()
