"""Seasonality and discount charts (matplotlib + seaborn)."""
import calendar
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from config import CHARTS, TABLES

sns.set_theme(style="whitegrid")
monthly = pd.read_csv(TABLES / "monthly_trend.csv", parse_dates=["year_month"])
discount = pd.read_csv(TABLES / "discount_impact.csv")

def save(name):
    plt.tight_layout()
    plt.savefig(CHARTS / name, dpi=150)
    plt.close()

# 1. Monthly sales and profit
plt.figure(figsize=(13, 5))
plt.plot(monthly.year_month, monthly.sales / 1e6, marker="o", ms=3, label="Sales")
plt.plot(monthly.year_month, monthly.profit / 1e6, marker="o", ms=3, label="Profit")
plt.title("Monthly sales and profit, 2021-2025")
plt.ylabel("Millions")
plt.ylim(0)
plt.legend()
save("01_monthly_trend.png")

# 2. Average month-on-month change by calendar month
monthly["month"] = monthly.year_month.dt.month
season = monthly.groupby("month").agg(
    avg_sales=("sales", "mean"), avg_mom_pct=("mom_pct", "mean"),
    avg_mom_change=("mom_change", "mean"), avg_profit=("profit", "mean"))
season.index = [calendar.month_abbr[m] for m in season.index]
season.round(2).to_csv(TABLES / "seasonality.csv", index_label="month")

plt.figure(figsize=(11, 5))
colors = ["#c0392b" if v < 0 else "#2e86c1" for v in season.avg_mom_pct]
bars = plt.bar(season.index, season.avg_mom_pct, color=colors)
plt.bar_label(bars, fmt="%.1f%%", padding=3)
plt.title("Average month-on-month sales change (January compares with December)")
plt.ylabel("% change")
plt.margins(y=0.12)
save("02_sales_drop_by_month.png")

# 3. Discount vs margin and loss-making lines
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
labels = discount.discount_band.str.split(": ").str[1]
for ax, col, title, color in [
        (axes[0], "margin_pct", "Profit margin %", "#2e86c1"),
        (axes[1], "loss_making_pct", "Loss-making line items %", "#c0392b")]:
    sns.barplot(x=labels, y=discount[col], ax=ax, color=color)
    ax.bar_label(ax.containers[0], fmt="%.1f")
    ax.set(title=title, xlabel="Discount band", ylabel="")
save("03_discount_impact.png")

# 4. Sales up, profit flat: average by calendar month
ax = season[["avg_sales", "avg_profit"]].div(1e6).plot.bar(figsize=(11, 5), rot=0)
ax.set(title="Average sales vs profit by month", ylabel="Millions")
ax.legend(["Sales", "Profit"])
save("04_sales_vs_profit_by_month.png")
print(season.round(2).to_string())
