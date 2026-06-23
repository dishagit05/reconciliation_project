import os
import yaml
from typing import Dict, Any, Optional

from ..engine import ReconChecker


def load_config(path: str) -> Dict[str, Any]:
    with open(path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def run_checkpoint(config_path: str, run_date: str, output_dir: str, generate_dashboard: bool = False, dashboard_out: Optional[str] = None) -> Dict[str, Any]:
    cfg = load_config(config_path)
    src_a = cfg['source_a']
    src_b = cfg['source_b']
    checkpoint_name = 'ej-switch'
    checker = ReconChecker(checkpoint=checkpoint_name)
    res = checker.run(src_a, src_b, run_date, output_dir)

    if generate_dashboard:
        # generate dashboard from produced CSVs
        from ..reports import generate_html_dashboard
        summary_path = f"{output_dir}/summary_{checkpoint_name}_{run_date}.csv"
        breaks_path = f"{output_dir}/breaks_{checkpoint_name}_{run_date}.csv"
        out = dashboard_out or f"{output_dir}/dashboard_{checkpoint_name}_{run_date}.html"
        generate_html_dashboard(summary_path, breaks_path, out)
        res['dashboard'] = out

    return res


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', default=os.path.join(os.path.dirname(__file__), '..', 'configs', 'ej_vs_switch.yml'))
    parser.add_argument('--run-date', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--generate-dashboard', action='store_true', help='Generate static dashboard HTML after run')
    parser.add_argument('--dashboard-out', required=False, help='Output path for dashboard HTML')
    args = parser.parse_args()
    run_checkpoint(args.config, args.run_date, args.out, generate_dashboard=args.generate_dashboard, dashboard_out=args.dashboard_out)
