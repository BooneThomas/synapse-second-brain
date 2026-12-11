"""Tests for the CLI."""

import subprocess
import sys


def test_help() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "synapse" in result.stdout.lower()
    assert "ingest" in result.stdout
    assert "build" in result.stdout
    assert "eval" in result.stdout
    assert "serve" in result.stdout
    assert "check-visual" in result.stdout


def test_version() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "--version"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "0.1.0" in result.stdout
