"""Typer CLI application definition for the squadron framework."""

from __future__ import annotations

import importlib.metadata
from pathlib import Path

import typer
from dotenv import load_dotenv

from squadron.cli.commands.auth import auth_app
from squadron.cli.commands.benchmark import benchmark_app
from squadron.cli.commands.branch_run import branch_run
from squadron.cli.commands.checks_run import checks_run
from squadron.cli.commands.commit_run import commit_run
from squadron.cli.commands.config import config_app
from squadron.cli.commands.dispatch_run import dispatch_run
from squadron.cli.commands.doctor import doctor
from squadron.cli.commands.events import events_app
from squadron.cli.commands.fix_prompt_run import fix_prompt_run
from squadron.cli.commands.install import install_commands, uninstall_commands
from squadron.cli.commands.metrology import metrology_app
from squadron.cli.commands.models import models_app
from squadron.cli.commands.onboard import onboard_app
from squadron.cli.commands.overview import overview
from squadron.cli.commands.param_parsing import STRAY_PARAM_COMMAND
from squadron.cli.commands.pipelines import pipelines_app
from squadron.cli.commands.pools import pools_app
from squadron.cli.commands.pr import pr_app
from squadron.cli.commands.replay import replay_app
from squadron.cli.commands.review import review_app
from squadron.cli.commands.review_outcome import outcome_app

# Imported for their side effect only: they register "pr" and "show" on review_app via
# @review_app.command(). Must run before review_app is added to `app` below.
from squadron.cli.commands.review_pr import (
    review_pr as _review_pr,  # noqa: F401  # pyright: ignore[reportUnusedImport]
)
from squadron.cli.commands.review_show import (
    review_show as _review_show,  # noqa: F401  # pyright: ignore[reportUnusedImport]
)
from squadron.cli.commands.run import run as run_command
from squadron.cli.commands.runs import runs_app
from squadron.cli.commands.setup import setup
from squadron.cli.commands.skills import skills_app
from squadron.cli.commands.stats import stats_app
from squadron.cli.commands.summary_instructions import summary_instructions
from squadron.cli.commands.summary_run import summary_run
from squadron.cli.commands.tools import tools

_HELP = """Review work with AI models and run multi-step agent workflows from the terminal.

AI agents: run `sq overview` to learn what squadron does and when to use it.
"""

app = typer.Typer(
    name="squadron",
    help=_HELP,
    no_args_is_help=True,
)

review_app.add_typer(outcome_app, name="outcome")
app.add_typer(review_app, name="review")
app.add_typer(models_app, name="models")
app.add_typer(pools_app, name="pools")
app.add_typer(pipelines_app, name="pipelines")
app.add_typer(runs_app, name="runs")
app.add_typer(config_app, name="config")
app.add_typer(metrology_app, name="metrology")
app.add_typer(metrology_app, name="metr", hidden=True)  # shorthand (slice 948 D7)
app.add_typer(auth_app, name="auth")
app.add_typer(skills_app, name="skills")
app.add_typer(events_app, name="events")
app.add_typer(pr_app, name="pr")
app.add_typer(stats_app, name="stats")
app.add_typer(replay_app, name="replay")
app.add_typer(benchmark_app, name="benchmark")
app.add_typer(onboard_app, name="onboard")
app.command("overview")(overview)
app.command("run", **STRAY_PARAM_COMMAND)(run_command)
app.command("doctor")(doctor)
app.command("tools")(tools)
app.command("setup")(setup)
app.command("install-commands")(install_commands)
app.command("uninstall-commands")(uninstall_commands)
app.command("_summary-instructions", hidden=True)(summary_instructions)
app.command("_summary-run", hidden=True)(summary_run)
app.command("_dispatch-run", hidden=True)(dispatch_run)
app.command("_commit", hidden=True)(commit_run)
app.command("_fix-prompt", hidden=True)(fix_prompt_run)
app.command("_branch", hidden=True)(branch_run)
app.command("_checks", hidden=True)(checks_run)


def _load_env_file() -> None:
    """Load ``.env`` from the current directory into the process environment.

    Called when the CLI runs, never at import, so importing squadron does not
    read the working directory's credentials.
    """
    load_dotenv(dotenv_path=Path.cwd() / ".env")


def version_callback(value: bool) -> None:
    if value:
        print(f"squadron {importlib.metadata.version('squadron-ai')}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        callback=version_callback,
        is_eager=True,
        help="Show version and exit.",
    ),
) -> None:
    # No docstring: typer would show it as the help text in place of _HELP.
    _load_env_file()
