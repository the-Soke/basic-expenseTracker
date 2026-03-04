# Basic Expense Tracker

A simple command-line expense tracker built with Python and Pandas.

## Features
- Add expenses with date, category, amount, and optional description
- View all expenses (newest first) with running total
- Generate monthly reports by category against a budget
- Optional bar chart visualization when Matplotlib is installed

## Requirements
- Python 3.9+
- pandas
- matplotlib (optional, for charts)

Install dependencies:

```bash
pip install pandas matplotlib
```

If you do not want charts, install only:

```bash
pip install pandas
```

## Run

```bash
python expense_tracker.py
```

The app stores data in `expenses.csv` in the project root.

## Menu
1. Add expense
2. View all expenses
3. Monthly report + breakdown
4. Exit

## Notes
- Date input format is `YYYY-MM-DD` when adding expenses.
- Monthly report input format is `YYYY-MM`.
- If date is left empty while adding an expense, today's date is used.
