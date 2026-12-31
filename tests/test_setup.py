"""Phase 1 checks: is the development environment ready?

These tests check the setup only, not any Sudoku features.
"""

import importlib
import sys
from importlib.metadata import version
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def read_pinned_versions():
    """Return (package, version) pairs from requirements.txt."""
    pins = []
    text = (PROJECT_ROOT / "requirements.txt").read_text(encoding="utf-8")
    for line in text.splitlines():
        requirement = line.split("#")[0].strip()  # Ignore comments
        if requirement:
            name, pinned = requirement.split("==")
            pins.append((name, pinned))
    return pins


def test_python_version():
    assert sys.version_info[:2] == (3, 13), "Use the Python 3.13 environment"


def test_running_inside_virtual_environment():
    # Inside a virtual environment these two paths are different.
    assert sys.prefix != sys.base_prefix, "Use .venv's Python"


@pytest.mark.parametrize("name, pinned", read_pinned_versions())
def test_dependency_imports_with_pinned_version(name, pinned):
    importlib.import_module(name)
    assert version(name) == pinned


@pytest.mark.parametrize("package", ["core", "algorithms", "evaluation", "ui"])
def test_project_package_imports(package):
    module = importlib.import_module(package)
    # Make sure we imported our folder, not another package with this name.
    assert Path(module.__file__).parent == PROJECT_ROOT / package
