from click.testing import CliRunner

from trading_bot.cli import cli


def test_cli_help_lists_all_subcommands():
    result = CliRunner().invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "backtest" in result.output
    assert "paper-trade" in result.output
    assert "dashboard" in result.output


def test_dashboard_help_does_not_start_a_server():
    result = CliRunner().invoke(cli, ["dashboard", "--help"])
    assert result.exit_code == 0
    assert "--port" in result.output
    assert "--no-browser" in result.output
