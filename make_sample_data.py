"""Creates sample_sales.csv with made-up (random) data for the demo."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 1200
sales = rng.gamma(2.0, 120, n).round(2)
pd.DataFrame({
    "Order Date": pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, n), unit="D"),
    "Region": rng.choice(["North", "South", "East", "West"], n),
    "Category": rng.choice(["Furniture", "Office Supplies", "Technology"], n),
    "Sales": sales,
    "Profit": (sales * rng.normal(0.14, 0.12, n)).round(2),
}).to_csv("sample_sales.csv", index=False)
print("sample_sales.csv created")
