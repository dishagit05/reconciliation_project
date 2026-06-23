import argparse
import os
from .reports import generate_html_dashboard


def main():
    p = argparse.ArgumentParser(description='Generate reconciliation dashboard HTML from summary and breaks CSVs')
    p.add_argument('--summary', required=True, help='Path to summary CSV')
    p.add_argument('--breaks', required=True, help='Path to breaks CSV')
    p.add_argument('--out', required=False, help='Output HTML path', default=None)
    args = p.parse_args()

    out = args.out or os.path.join(os.getcwd(), 'dashboard.html')
    generate_html_dashboard(args.summary, args.breaks, out)
    print(f'Wrote dashboard: {out}')


if __name__ == '__main__':
    main()
