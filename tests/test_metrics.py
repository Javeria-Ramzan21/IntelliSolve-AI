"""Tests for the counters and stopwatch."""

import pytest

from core import metrics as metrics_module
from core.metrics import SearchMetrics, SolveResult, SolveStatus


@pytest.fixture
def fake_clock(monkeypatch):
    """Replace the real clock with one that reads 10.0 and then 12.5."""
    readings = iter([10.0, 12.5])
    monkeypatch.setattr(metrics_module.time, "perf_counter", lambda: next(readings))


def test_everything_starts_at_zero():
    metrics = SearchMetrics()
    assert (metrics.nodes, metrics.backtracks, metrics.elapsed_seconds) == (0, 0, 0.0)


def test_elapsed_time(fake_clock):
    with SearchMetrics() as metrics:
        pass
    assert metrics.elapsed_seconds == 2.5


def test_clock_stops_even_after_an_error(fake_clock):
    metrics = SearchMetrics()
    with pytest.raises(RuntimeError):
        with metrics:
            raise RuntimeError("search failed")
    assert metrics.elapsed_seconds == 2.5


def test_result_has_no_solution_by_default():
    result = SolveResult("Example", SolveStatus.UNSOLVABLE, SearchMetrics())
    assert result.solution is None
