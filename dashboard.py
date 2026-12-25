"""Builds report.html from a sales CSV.

Usage: python dashboard.py [file.csv]
Needs the columns: Order Date, Region, Category, Sales, Profit
"""
import base64
import io
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

COLUMNS = ["Order Date", "Region", "Category", "Sales", "Profit"]


def load(path):
    try:
        data = pd.read_csv(path)
    except UnicodeDecodeError:
        data = pd.read_csv(path, encoding="cp1252")
    missing = [c for c in COLUMNS if c not in data.columns]
    if missing:
        sys.exit(f"Missing columns: {', '.join(missing)}")
    data["Order Date"] = pd.to_datetime(data["Order Date"], errors="coerce")
    return data.drop_duplicates().dropna(subset=COLUMNS)


def chart(series, title, kind):
    fig, ax = plt.subplots(figsize=(8, 3.6))
    series.plot(kind=kind, ax=ax, color="#0f766e")
    ax.set_title(title)
    ax.set_xlabel("")
    ax.tick_params(axis="x", rotation=0)
    fig.tight_layout()
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=110)
    plt.close(fig)
    return f'<img alt="{title}" src="data:image/png;base64,{base64.b64encode(buffer.getvalue()).decode()}">'


def main():
    data = load(sys.argv[1] if len(sys.argv) > 1 else "sample_sales.csv")
    monthly = data.groupby(data["Order Date"].dt.to_period("M"))["Sales"].sum()
    monthly.index = monthly.index.strftime("%b")
    cards = {
        "Total sales": f"{data['Sales'].sum():,.0f}",
        "Total profit": f"{data['Profit'].sum():,.0f}",
        "Orders": f"{len(data):,}",
        "Profit margin": f"{data['Profit'].sum() / data['Sales'].sum():.1%}",
    }
    html = ('<!doctype html><meta charset="utf-8"><title>Sales Dashboard</title>'
            '<style>body{font-family:system-ui;max-width:900px;margin:auto;padding:20px}img{width:100%}'
            '.c{display:inline-block;border:1px solid #ddd;border-radius:8px;padding:12px 24px;margin:4px}</style>'
            '<h1>Sales Dashboard</h1>')
    html += "".join(f'<div class="c">{k}<h2>{v}</h2></div>' for k, v in cards.items())
    html += chart(monthly, "Sales by month", "line")
    html += chart(data.groupby("Region")["Sales"].sum().sort_values(ascending=False), "Sales by region", "bar")
    html += chart(data.groupby("Category")["Profit"].sum().sort_values(ascending=False), "Profit by category", "bar")
    with open("report.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("report.html created")


if __name__ == "__main__":
    main()
