"""Entry point: load data → generate charts → build PDF."""

import sys
from pathlib import Path

# Ensure we can import sibling modules regardless of cwd
sys.path.insert(0, str(Path(__file__).parent))

from data_loader import load_all
from chart_generator import generate_all_charts
from pdf_builder import build_pdf


def main() -> None:
    base = Path(__file__).parent

    print("Loading sales data...")
    data = load_all(str(base / "data" / "sales_data.json"))
    print(f"  Loaded {len(data['records'])} records.")

    print("Generating charts...")
    chart_paths = generate_all_charts(data, out_dir=str(base / "charts"))
    for name, path in chart_paths.items():
        print(f"  Saved {name}: {path}")

    print("Building PDF...")
    output_path = str(base / "output" / "sales_report.pdf")
    result = build_pdf(data, chart_paths, output_path=output_path)
    print(f"\nSuccess! Report saved to: {result}")


if __name__ == "__main__":
    main()
