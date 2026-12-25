"""Student Expense Tracker - Version 1 (SQLite storage, CSV reports)."""
import csv
import sqlite3
from datetime import date, datetime
from pathlib import Path

FOLDER = Path(__file__).parent
CATEGORIES = ["Food", "Travel", "Books", "Hostel", "Entertainment", "Other"]


def connect():
    db = sqlite3.connect(FOLDER / "expenses.db")
    db.execute("""CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY, day TEXT, category TEXT,
        amount REAL, note TEXT)""")
    return db


def show(rows):
    if not rows:
        print("No records found.")
        return
    for i, day, category, amount, note in rows:
        print(f"{i:<4}{day}  {category:<14}Rs.{amount:>9.2f}  {note}")
    print(f"Total: Rs.{sum(r[3] for r in rows):.2f}")


def add_expense(db):
    try:
        amount = float(input("Amount: "))
        if not 0 < amount < 10_000_000:
            raise ValueError
        text = input("Date YYYY-MM-DD (Enter = today): ").strip()
        day = datetime.strptime(text, "%Y-%m-%d").date() if text else date.today()
        for number, name in enumerate(CATEGORIES, 1):
            print(f"{number}. {name}")
        choice = int(input("Category number: "))
        if not 1 <= choice <= len(CATEGORIES):
            raise ValueError
    except ValueError:
        print("Invalid input. Expense not saved.")
        return
    note = input("Note: ").strip()
    with db:
        db.execute("INSERT INTO expenses (day, category, amount, note) VALUES (?,?,?,?)",
                   (day.isoformat(), CATEGORIES[choice - 1], amount, note))
    print("Saved!")


def view_spending(db):
    period = input("Day (YYYY-MM-DD) or month (YYYY-MM): ").strip()
    if len(period) not in (7, 10):
        print("Invalid format.")
        return
    show(db.execute("SELECT * FROM expenses WHERE day LIKE ? ORDER BY day",
                    (period + "%",)).fetchall())


def search(db):
    word = f"%{input('Search (note or category): ').strip()}%"
    show(db.execute("SELECT * FROM expenses WHERE note LIKE ? OR category LIKE ? ORDER BY day",
                    (word, word)).fetchall())


def report(db):
    rows = db.execute("SELECT category, SUM(amount) FROM expenses "
                      "GROUP BY category ORDER BY SUM(amount) DESC").fetchall()
    if not rows:
        print("No expenses yet.")
        return
    total = sum(amount for _, amount in rows)
    for category, amount in rows:
        print(f"{category:<14}Rs.{amount:>9.2f}  {amount / total:.0%}")
    print(f"Total: Rs.{total:.2f}")
    with open(FOLDER / "report.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["ID", "Date", "Category", "Amount", "Note"])
        writer.writerows(db.execute("SELECT * FROM expenses ORDER BY day"))
    print("All records exported to report.csv")


def main():
    db = connect()
    actions = {"1": add_expense, "2": view_spending, "3": search, "4": report}
    while True:
        print("\n1.Add  2.Daily/Monthly  3.Search  4.Report  5.Exit")
        choice = input("Choose: ").strip()
        if choice == "5":
            break
        if choice in actions:
            actions[choice](db)
        else:
            print("Invalid choice.")
    db.close()


if __name__ == "__main__":
    main()
