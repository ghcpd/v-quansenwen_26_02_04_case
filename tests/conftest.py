"""Pytest configuration to ensure the local package is used during tests."""
from pathlib import Path
import sys

# Prepend the local 'src' directory to sys.path so tests import the project package
ROOT = Path(__file__).resolve().parents[1]
SRC = str(ROOT / "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)
