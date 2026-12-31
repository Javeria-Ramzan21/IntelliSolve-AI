"""Tests for saving benchmark results and drawing the report charts."""

import pytest

from data.puzzles import PUZZLES
from evaluation import charts
from evaluation.benchmark import ALGORITHM_NAMES, build_report, run_benchmark
from evaluation.charts import draw_chart, load_results


def test_saved_results_can_be_read_back(tmp_path):
    rows = run_benchmark(PUZZLES[:1], repeats=1)
    path = tmp_path / "results.md"
    path.write_text(build_report(rows, repeats=1), encoding="utf-8")
    loaded = load_results(path)
    assert [row["Algorithm"] for row in loaded] == list(ALGORITHM_NAMES)
    assert loaded[0]["Nodes"] == f"{rows[0].nodes:,}"


def test_project_results_cover_every_puzzle_and_algorithm():
    assert [(row["Puzzle"], row["Algorithm"]) for row in load_results()] == [
        (puzzle.name, name) for puzzle in PUZZLES for name in ALGORITHM_NAMES
    ]


def test_chart_shows_the_saved_values_of_the_search_solvers():
    results = load_results()
    (axes,) = draw_chart(results, "Nodes", "Title", "Nodes").axes
    drawn = {line.get_label(): list(line.get_xdata()) for line in axes.get_lines()}
    assert list(drawn) == list(ALGORITHM_NAMES[:3])  # Not the logic engine
    for name, values in drawn.items():
        assert values == [float(row["Nodes"].replace(",", ""))
                          for row in results if row["Algorithm"] == name]


def test_readme_shows_the_saved_results():
    from evaluation.benchmark import RESULTS_FILE
    readme = (RESULTS_FILE.parent.parent / "README.md").read_text(encoding="utf-8")
    for line in RESULTS_FILE.read_text(encoding="utf-8").splitlines():
        if line.startswith("|"):
            assert line in readme


def test_command_explains_missing_results(monkeypatch, tmp_path):
    monkeypatch.setattr(charts, "RESULTS_FILE", tmp_path / "missing.md")
    monkeypatch.setattr(charts, "IMAGES", tmp_path / "images")
    with pytest.raises(SystemExit, match="evaluation.benchmark --save"):
        charts.main()
    assert not charts.IMAGES.exists()


def test_command_saves_both_charts(monkeypatch, tmp_path):
    monkeypatch.setattr(charts, "IMAGES", tmp_path / "images")
    charts.main()
    assert sorted(path.name for path in charts.IMAGES.iterdir()) == [
        "chart_nodes.png", "chart_time.png"]
