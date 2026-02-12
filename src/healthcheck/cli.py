import asyncio
import typer

from .checker import run_checks
from .config import load_config
from .report import exit_code, print_report, print_summary, write_json_report

app = typer.Typer(no_args_is_help=True, invoke_without_command=True)

@app.callback()
def main(
    config: str = typer.Option(..., "--config", "-c", help="Path to YAML/JSON config"),
    json_out: str | None = typer.Option(None, "--json", help="Write report to JSON file"),
    no_summary: bool = typer.Option(False, "--no-summary", help="Do not print summary line"),
):
    """Async HTTP healthcheck CLI."""
    run_cfg, services = load_config(config)
    results = asyncio.run(run_checks(run_cfg, services))

    print_report(results)

    if not no_summary:
        print_summary(results)

    if json_out:
        write_json_report(results, json_out)

    raise typer.Exit(code=exit_code(results))

def entrypoint():
    app()
