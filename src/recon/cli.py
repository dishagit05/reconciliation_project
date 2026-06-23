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


@cli.command('run-all')
@click.option('--run-date', required=True)
@click.option('--output-dir', required=True)
@click.option('--generate-dashboards', is_flag=True, default=False, help='Generate static dashboards for each checkpoint')
def run_all(run_date, output_dir, generate_dashboards):
    """Run all three checkpoints in sequence: ej_vs_switch, switch_vs_payments, payments_vs_fps."""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    results = {}

    # EJ <-> Switch
    from .checkpoints.ej_vs_switch import run_checkpoint as run_ej
    res = run_ej(str(Path('src/recon/configs/ej_vs_switch.yml')), run_date, output_dir, generate_dashboard=generate_dashboards)
    results['ej-switch'] = res
    click.echo(f"ej-switch: audit={res.get('audit_id')} breaks={res.get('breaks_count')}")

    # Switch <-> Payments
    from .checkpoints.switch_vs_payments import run_checkpoint as run_switch
    res = run_switch(str(Path('src/recon/configs/switch_vs_payments.yml')), run_date, output_dir, generate_dashboard=generate_dashboards)
    results['switch-payments'] = res
    click.echo(f"switch-payments: audit={res.get('audit_id')} breaks={res.get('breaks_count')}")

    # Payments <-> FPS
    from .checkpoints.payments_vs_fps import run_checkpoint as run_payments
    res = run_payments(str(Path('src/recon/configs/payments_vs_fps.yml')), run_date, output_dir, generate_dashboard=generate_dashboards)
    results['payments-fps'] = res
    click.echo(f"payments-fps: audit={res.get('audit_id')} breaks={res.get('breaks_count')}")

    click.echo('All checkpoints complete')


if __name__ == '__main__':
    cli()
