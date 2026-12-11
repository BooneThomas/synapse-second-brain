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


def test_ingest_help() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "ingest", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "--config" in result.stdout


def test_build_missing_config() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "build"],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0


def test_eval_help() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "eval", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "--config" in result.stdout


def test_serve_help() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "serve", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0


def test_no_command_shows_help() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "ingest" in result.stdout


def test_check_visual_help() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "check-visual", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0


def test_unknown_command_fails() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "nonexistent-cmd"],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0


def test_build_help() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "build", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "--config" in result.stdout


def test_ingest_missing_config() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "ingest"],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
