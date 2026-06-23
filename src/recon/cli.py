import click
from .engine import ReconChecker
from pathlib import Path


@click.group()
def cli():
    pass


@cli.command()
@click.option('--checkpoint', required=True)
@click.option('--file-a', required=True)
@click.option('--file-b', required=True)
@click.option('--run-date', required=True)
@click.option('--output-dir', required=True)
def run(checkpoint, file_a, file_b, run_date, output_dir):
    """Run a single checkpoint comparison between two CSV files."""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    checker = ReconChecker(checkpoint)
    res = checker.run(file_a, file_b, run_date, output_dir)
    click.echo(f"Audit: {res['audit_id']}; breaks: {res['breaks_count']}")


if __name__ == '__main__':
    cli()
