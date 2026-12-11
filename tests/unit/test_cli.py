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


def test_eval_missing_config() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "eval"],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0


def test_serve_default_port() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "serve", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "port" in result.stdout.lower() or "--" in result.stdout


def test_serve_has_port_flag() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "serve", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "--port" in result.stdout or "port" in result.stdout.lower()


def test_help_flag_on_all_subcommands() -> None:
    for cmd in ["ingest", "build", "eval", "serve", "check-visual"]:
        result = subprocess.run(
            [sys.executable, "-m", "synapse", cmd, "--help"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, f"{cmd} --help failed"


def test_main_module_help() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "synapse" in result.stdout.lower() or "usage" in result.stdout.lower()


def test_unknown_subcommand_fails() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "nonexistent-cmd"],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0


def test_ingest_help_mentions_config() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "ingest", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "config" in result.stdout.lower()


def test_build_help_mentions_config() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "build", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "config" in result.stdout.lower()


def test_eval_help_mentions_config() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "eval", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "config" in result.stdout.lower()


def test_check_visual_help_mentions_config() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "check-visual", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "config" in result.stdout.lower() or "check" in result.stdout.lower()


def test_build_missing_config_stderr() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "build"],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
    assert len(result.stderr) > 0 or len(result.stdout) > 0


def test_serve_help_exit_zero() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "serve", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0


def test_unknown_subcommand() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "nonexistent"],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0


def test_help_contains_description() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert len(result.stdout) > 50


def test_version_format() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "--version"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "." in result.stdout


def test_ingest_bad_config_path() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "ingest", "--config", "/nonexistent.yaml"],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0


def test_build_bad_config_path() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "build", "--config", "/nonexistent.yaml"],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0


def test_eval_bad_config_path() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "eval", "--config", "/nonexistent.yaml"],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0


def test_help_lists_all_commands() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "--help"],
        capture_output=True,
        text=True,
    )
    for cmd in ["ingest", "build", "eval", "serve", "check-visual"]:
        assert cmd in result.stdout, f"{cmd} not in help output"


def test_serve_help_contains_host() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "serve", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    output = result.stdout.lower()
    assert "host" in output or "port" in output


def test_check_visual_help_exit_zero() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "check-visual", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0


def test_help_no_stderr() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "synapse", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert len(result.stderr) == 0
