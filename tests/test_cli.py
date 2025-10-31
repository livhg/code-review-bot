"""Tests for CLI module."""

from click.testing import CliRunner

from code_review_bot.cli.main import main


def test_main_help() -> None:
    """Test that main command shows help."""
    runner = CliRunner()
    result = runner.invoke(main, ["--help"])
    assert result.exit_code == 0
    assert "AI-powered code review tool" in result.output


def test_review_command() -> None:
    """Test review command basic functionality."""
    runner = CliRunner()
    result = runner.invoke(main, ["review"])
    assert result.exit_code == 0
    assert "coming soon" in result.output


def test_health_command() -> None:
    """Test health check command."""
    runner = CliRunner()
    result = runner.invoke(main, ["health"])
    assert result.exit_code == 0
    assert "OK" in result.output

