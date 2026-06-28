# Sales Report Generator

Generates a styled PDF sales report from a JSON data file. Produces 4 matplotlib charts and compiles them into a multi-section PDF with a cover page, clickable table of contents, KPI summary, and full data table.

## Project Structure

```
sales_report/
├── data/
│   └── sales_data.json       # Source data (84 monthly sales records)
├── charts/                   # Auto-generated chart images (PNG)
├── output/                   # Generated PDF report
├── data_loader.py            # Loads JSON and computes aggregated metrics
├── chart_generator.py        # Generates 4 charts using matplotlib
├── pdf_builder.py            # Builds the PDF using ReportLab Platypus
└── generate_report.py        # Entry point
```

## Requirements

Python 3.10+ and the following packages:

```
matplotlib
reportlab
```

Install with:

```bash
pip install matplotlib reportlab
```

## Usage

Run from inside the `sales_report/` directory:

```bash
python generate_report.py
```

Output is saved to `output/sales_report.pdf`.

## What It Generates

### Charts (`charts/`)
| File | Description |
|---|---|
| `monthly_revenue.png` | Bar chart of revenue per month |
| `category_pie.png` | Pie chart of revenue by product category |
| `mom_trend.png` | Line chart showing month-over-month revenue trend |
| `top_products.png` | Horizontal bar chart of top 5 products by revenue |

### PDF Sections
- **Cover page** — report title, generated date, and 3 KPI summary boxes (total revenue, units sold, best month)
- **Table of Contents** — clickable entries with internal bookmarks
- **Executive Summary** — narrative overview and styled KPI table with alternating row colors
- **Charts & Visualizations** — all 4 charts embedded with titles and descriptions
- **Detailed Sales Records** — full data table with alternating row colors and sticky header

## Data Format

`sales_data.json` is a JSON array of records with these fields:

| Field | Type | Example |
|---|---|---|
| `month` | string | `"Jan"` |
| `product` | string | `"Laptop Pro X1"` |
| `category` | string | `"Electronics"` |
| `units_sold` | integer | `120` |
| `revenue` | float | `144000` |
| `region` | string | `"North"` |

To use your own data, replace `data/sales_data.json` with a file matching this schema.

## Color Theme

| Name | Hex |
|---|---|
| Dark Navy | `#1a1a2e` |
| Navy | `#16213e` |
| Blue | `#0f3460` |
| Accent Red | `#e94560` |
