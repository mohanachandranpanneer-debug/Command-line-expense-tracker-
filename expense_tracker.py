"""Command-Line Expense Tracker. Run: python expense_tracker.py"""
import csv
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

DATA_FILE = Path(__file__).with_name("expenses.csv")
FIELDS = ["date", "category", "amount", "note"]


def ask_date():
    while True:
        text = input("Date (YYYY-MM-DD, Enter = today): ").strip()
        if not text:
            return date.today().isoformat()
        try:
            return datetime.strptime(text, "%Y-%m-%d").date().isoformat()
        except ValueError:
            print("Invalid date. Example: 2026-12-25")


def ask_amount():
    while True:
        text = input("Amount: ").strip()
        if not text:
            print("Amount cannot be empty.")
            continue
        try:
            amount = Decimal(text)
        except InvalidOperation:
            print("Amount must be a number, e.g. 150 or 99.50")
            continue
        if not amount.is_finite():
            print("Amount must be a normal number.")
        elif amount < 0:
            print("Amount cannot be negative.")
        elif amount == 0:
            print("Amount must be more than zero.")
        else:
            return amount


def load_expenses():
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_expense(expense):
    new_file = not DATA_FILE.exists() or DATA_FILE.stat().st_size == 0
    with DATA_FILE.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerow(expense)


def add_expense():
    day = ask_date()
    category = input("Category (food, travel...): ").strip().title() or "Other"
    amount = ask_amount()
    note = input("Note: ").strip()
    save_expense({"date": day, "category": category, "amount": amount, "note": note})
    print("Expense saved.")


def monthly_summary():
    month = input("Month (YYYY-MM): ").strip()
    try:
        month = datetime.strptime(month, "%Y-%m").strftime("%Y-%m")
    except ValueError:
        print("Invalid month. Example: 2026-12")
        return
    rows = [e for e in load_expenses() if e["date"].startswith(month)]
    if not rows:
        print("No expenses found for", month)
        return

    totals = {}
    for e in rows:
        totals[e["category"]] = totals.get(e["category"], 0) + Decimal(e["amount"])
    largest = max(rows, key=lambda e: Decimal(e["amount"]))

    print(f"\n--- Summary for {month} ---")
    print(f"Total spent: {sum(totals.values()):.2f}")
    print("Per category:")
    for category, total in sorted(totals.items()):
        print(f"  {category}: {total:.2f}")
    print(f"Largest expense: {Decimal(largest['amount']):.2f} "
          f"({largest['category']}, {largest['date']}) {largest['note']}")


def main():
    while True:
        print("\n1. Add expense\n2. Monthly summary\n3. Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            add_expense()
        elif choice == "2":
            monthly_summary()
        elif choice == "3":
            break
        else:
            print("Please choose 1, 2 or 3.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nBye!")
