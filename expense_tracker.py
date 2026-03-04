"""
Expense Tracker — powered by Pandas (+ optional Matplotlib charts)
Usage:
    python expense_tracker.py
"""

import os
import sys
from datetime import datetime

import pandas as pd

# ── optional matplotlib ────────────────────────────────────────────────────────
try:
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

# ── config ─────────────────────────────────────────────────────────────────────
CSV_FILE = "expenses.csv"
COLUMNS   = ["date", "category", "cost", "description"]
CATEGORIES = [
    "Food & Dining",
    "Transport",
    "Housing",
    "Healthcare",
    "Entertainment",
    "Shopping",
    "Utilities",
    "Education",
    "Other",
]

# ── helpers ────────────────────────────────────────────────────────────────────

def load_expenses() -> pd.DataFrame:
    """Load expenses from CSV, or return an empty DataFrame."""
    if os.path.exists(CSV_FILE):
        df = pd.read_csv(CSV_FILE, parse_dates=["date"])
        return df
    return pd.DataFrame(columns=COLUMNS)


def save_expenses(df: pd.DataFrame) -> None:
    """Persist the DataFrame to CSV."""
    df.to_csv(CSV_FILE, index=False, date_format="%Y-%m-%d")


def add_expense(df: pd.DataFrame) -> pd.DataFrame:
    """Interactively collect one expense and append it."""
    print("\n── Add New Expense ──────────────────────────────")

    # date
    while True:
        raw = input("Date (YYYY-MM-DD) [Enter = today]: ").strip()
        if not raw:
            date = datetime.today().date()
            break
        try:
            date = datetime.strptime(raw, "%Y-%m-%d").date()
            break
        except ValueError:
            print("  ✗  Invalid format. Use YYYY-MM-DD.")

    # category
    print("  Categories:")
    for i, cat in enumerate(CATEGORIES, 1):
        print(f"    {i:>2}. {cat}")
    while True:
        raw = input("  Choose category number: ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(CATEGORIES):
            category = CATEGORIES[int(raw) - 1]
            break
        print(f"  ✗  Enter a number between 1 and {len(CATEGORIES)}.")

    # cost
    while True:
        raw = input("  Amount ($): ").strip()
        try:
            cost = float(raw)
            if cost < 0:
                raise ValueError
            break
        except ValueError:
            print("  ✗  Enter a positive number.")

    # description (optional)
    description = input("  Description (optional): ").strip()

    new_row = pd.DataFrame([{
        "date":        pd.Timestamp(date),
        "category":    category,
        "cost":        cost,
        "description": description,
    }])
    df = pd.concat([df, new_row], ignore_index=True)
    save_expenses(df)
    print(f"  ✓  Expense of ${cost:.2f} ({category}) saved.")
    return df


# ── core analysis ──────────────────────────────────────────────────────────────

def filter_by_month(df: pd.DataFrame, year: int, month: int) -> pd.DataFrame:
    """Return only rows whose date falls in the given year/month."""
    mask = (df["date"].dt.year == year) & (df["date"].dt.month == month)
    return df[mask].copy()


def category_budget_breakdown(df: pd.DataFrame, budget: float) -> pd.DataFrame:
    """
    For a (possibly pre-filtered) DataFrame, compute per-category totals
    and their share of *budget*.
    """
    if df.empty:
        return pd.DataFrame(columns=["category", "total", "pct_of_budget"])

    summary = (
        df.groupby("category")["cost"]
        .sum()
        .reset_index()
        .rename(columns={"cost": "total"})
        .sort_values("total", ascending=False)
    )
    summary["pct_of_budget"] = (summary["total"] / budget * 100).round(2)
    return summary


def view_expenses(df: pd.DataFrame) -> None:
    """Print all expenses, newest first."""
    print("\n── All Expenses ─────────────────────────────────")
    if df.empty:
        print("  No expenses recorded yet.")
        return
    display = df.sort_values("date", ascending=False).copy()
    display["date"] = display["date"].dt.strftime("%Y-%m-%d")
    display["cost"] = display["cost"].map("${:.2f}".format)
    print(display.to_string(index=False))
    total = df["cost"].sum()
    print(f"\n  Total: ${total:.2f}  ({len(df)} entries)")


def monthly_report(df: pd.DataFrame) -> None:
    """Ask user for month/year and budget, then print a breakdown."""
    print("\n── Monthly Report ───────────────────────────────")

    while True:
        raw = input("  Month (YYYY-MM) [Enter = current month]: ").strip()
        if not raw:
            now = datetime.today()
            year, month = now.year, now.month
            break
        try:
            dt = datetime.strptime(raw, "%Y-%m")
            year, month = dt.year, dt.month
            break
        except ValueError:
            print("  ✗  Use YYYY-MM format.")

    while True:
        raw = input("  Monthly budget ($): ").strip()
        try:
            budget = float(raw)
            if budget <= 0:
                raise ValueError
            break
        except ValueError:
            print("  ✗  Enter a positive number.")

    subset = filter_by_month(df, year, month)
    month_label = datetime(year, month, 1).strftime("%B %Y")

    if subset.empty:
        print(f"  No expenses found for {month_label}.")
        return

    summary = category_budget_breakdown(subset, budget)
    total_spent = subset["cost"].sum()

    print(f"\n  {month_label}  |  Budget: ${budget:.2f}  |  Spent: ${total_spent:.2f}"
          f"  ({total_spent / budget * 100:.1f}% of budget)\n")

    # pretty-print
    col_w = [20, 10, 16]
    header = f"  {'Category':<{col_w[0]}} {'Total':>{col_w[1]}} {'% of Budget':>{col_w[2]}}"
    print(header)
    print("  " + "─" * (sum(col_w) + 4))
    for _, row in summary.iterrows():
        bar = "█" * int(row["pct_of_budget"] / 5)   # 1 block per 5 %
        pct_width = col_w[2] - 2
        print(f"  {row['category']:<{col_w[0]}} ${row['total']:>{col_w[1]-1}.2f}"
              f" {row['pct_of_budget']:>{pct_width}.1f}%  {bar}")

    remaining = budget - total_spent
    status = "over budget ✗" if remaining < 0 else "remaining ✓"
    print(f"\n  ${abs(remaining):.2f} {status}")

    # optional chart
    if MATPLOTLIB_AVAILABLE:
        _plot_bar_chart(summary, month_label, budget, total_spent)
    else:
        print("\n  (Install matplotlib for a bar chart: pip install matplotlib)")


# ── chart ──────────────────────────────────────────────────────────────────────

def _plot_bar_chart(
    summary: pd.DataFrame,
    month_label: str,
    budget: float,
    total_spent: float,
) -> None:
    """Render a horizontal bar chart of spending by category."""
    fig, ax = plt.subplots(figsize=(9, max(4, len(summary) * 0.7 + 1.5)))

    colors = plt.cm.RdYlGn_r(
        [v / budget for v in summary["total"]]
    )

    bars = ax.barh(summary["category"], summary["total"], color=colors, edgecolor="white")

    # budget line
    ax.axvline(budget, color="#e74c3c", linewidth=1.5, linestyle="--", label=f"Budget ${budget:,.2f}")

    # value labels
    for bar, val in zip(bars, summary["total"]):
        ax.text(
            bar.get_width() + budget * 0.01,
            bar.get_y() + bar.get_height() / 2,
            f"${val:,.2f}",
            va="center", fontsize=9,
        )

    ax.set_xlabel("Amount Spent ($)", fontsize=11)
    ax.set_title(
        f"Expense Breakdown — {month_label}\n"
        f"Total: ${total_spent:,.2f} / ${budget:,.2f} budget "
        f"({total_spent / budget * 100:.1f}%)",
        fontsize=13, fontweight="bold",
    )
    ax.legend(fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0, max(budget, summary["total"].max()) * 1.18)
    plt.tight_layout()
    plt.show()


# ── main menu ──────────────────────────────────────────────────────────────────

MENU = """
╔══════════════════════════════════╗
║       💰  Expense Tracker        ║
╠══════════════════════════════════╣
║  1. Add expense                  ║
║  2. View all expenses            ║
║  3. Monthly report + breakdown   ║
║  4. Exit                         ║
╚══════════════════════════════════╝
"""

def main() -> None:
    df = load_expenses()
    print(MENU)
    while True:
        choice = input("Choose an option (1-4): ").strip()
        if choice == "1":
            df = add_expense(df)
        elif choice == "2":
            view_expenses(df)
        elif choice == "3":
            monthly_report(df)
        elif choice == "4":
            print("\n  Goodbye! 👋\n")
            sys.exit(0)
        else:
            print("  ✗  Please enter 1, 2, 3, or 4.")
        print()


if __name__ == "__main__":
    main()
