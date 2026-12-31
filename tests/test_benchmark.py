"""Tests for the benchmark. Times vary, so only counts are compared exactly."""

import pytest

from algorithms import backtracking, forward_checking, mrv_solver
from data.puzzles import PUZZLES
from evaluation import benchmark
from evaluation.benchmark import (
    ALGORITHM_NAMES, LOGIC_NAME, format_success_rates, format_table, run_benchmark,
)


@pytest.fixture(scope="module")
def rows():
    """Run all four algorithms on all six puzzles once, for the whole file."""
    return run_benchmark(repeats=1)


def test_every_algorithm_runs_on_every_puzzle(rows):
    assert [(row.puzzle, row.algorithm) for row in rows] == [
        (puzzle.name, name) for puzzle in PUZZLES for name in ALGORITHM_NAMES
    ]


def test_search_solvers_solve_everything(rows):
    for row in rows:
        if row.algorithm != LOGIC_NAME:
            assert row.solved, row
            assert row.status == "Solved"


def test_logic_engine_solves_all_but_the_hard_puzzles(rows):
    for row in rows:
        if row.algorithm == LOGIC_NAME:
            expected = row.difficulty != "Hard"
            assert row.solved is expected
            assert row.solved_without_guessing is expected
            assert row.status == ("Solved" if expected else "Incomplete")


def test_only_metrics_that_apply_are_recorded(rows):
    for row in rows:
        assert row.median_seconds > 0
        if row.algorithm == LOGIC_NAME:
            assert row.nodes is None and row.backtracks is None
            assert row.deductions is not None
        else:
            assert row.nodes > 0 and row.backtracks >= 0
            assert row.deductions is None and row.solved_without_guessing is None


def test_counts_match_the_solvers(rows):
    sample = PUZZLES[0]
    for solver in (backtracking, mrv_solver, forward_checking):
        metrics = solver.solve(sample.grid).metrics
        row = next(r for r in rows
                   if (r.puzzle, r.algorithm) == (sample.name, solver.NAME))
        assert (row.nodes, row.backtracks) == (metrics.nodes, metrics.backtracks)


def test_repeated_runs(rows):
    repeated = run_benchmark(PUZZLES[:1], repeats=3)
    for old, new in zip(rows, repeated):
        assert (old.nodes, old.backtracks, old.deductions) == (
            new.nodes, new.backtracks, new.deductions)
        assert new.runs == 3
        assert new.fastest_seconds <= new.median_seconds <= new.slowest_seconds


def test_time_limit_counts_as_not_solved():
    results = run_benchmark(PUZZLES[:1], repeats=1, time_limit=0)
    assert [row.status for row in results] == ["Limit reached"] * 3 + ["Solved"]
    assert not results[0].solved


def test_zero_repeats_is_rejected():
    with pytest.raises(ValueError, match="at least 1"):
        run_benchmark(repeats=0)


def test_table_and_success_rates(rows):
    lines = format_table(rows).splitlines()
    assert len(lines) == 2 + 24  # Heading, divider and one line per result
    for heading in ("Puzzle", "Difficulty", "Algorithm", "Solved", "Median ms",
                    "Nodes", "Backtracks", "Deductions"):
        assert heading in lines[0]
    assert lines[2].count("N/A") == 2  # Basic: deductions, without guessing
    assert lines[5].count("N/A") == 2  # Logic: nodes, backtracks
    assert format_success_rates(rows).splitlines()[-1] == "Logic Engine: solved 4 of 6"


# --- Command line ---

@pytest.fixture
def run_command(monkeypatch, tmp_path):
    """Run main() on one puzzle. Never touch the project's saved results."""
    monkeypatch.setattr(benchmark, "RESULTS_FILE", tmp_path / "results.md")
    monkeypatch.setattr(benchmark, "run_benchmark",
                        lambda repeats: run_benchmark(PUZZLES[:1], repeats=repeats))

    def run(*arguments):
        monkeypatch.setattr("sys.argv", ["benchmark", *arguments])
        benchmark.main()
        return benchmark.RESULTS_FILE

    return run


@pytest.mark.parametrize("repeats", ["0", "-1", "abc", "1.5"])
def test_command_explains_invalid_repeats(run_command, capsys, repeats):
    with pytest.raises(SystemExit) as stopped:
        run_command("--repeats", repeats)
    assert stopped.value.code == 2  # argparse's code for a wrong command
    assert f"'{repeats}' is not a whole number of at least 1" in capsys.readouterr().err


def test_command_saves_only_when_asked(run_command, capsys):
    path = run_command("--repeats", "1")
    printed = capsys.readouterr().out
    assert "median of 1 runs" in printed
    assert "Saved to" not in printed
    assert not path.exists()

    path = run_command("--repeats", "1", "--save")
    assert "Saved to" in capsys.readouterr().out
    assert "| Wikipedia Example |" in path.read_text(encoding="utf-8")
