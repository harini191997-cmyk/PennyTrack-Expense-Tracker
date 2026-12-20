import csv
import io
import os
import sqlite3
from datetime import date
from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, Response, jsonify
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "development-secret-key")

DATABASE = os.environ.get(
    "DATABASE_PATH",
    os.path.join(app.instance_path, "expenses.db")
)

os.makedirs(app.instance_path, exist_ok=True)


def get_db():
    db_path = app.config.get("DATABASE_PATH") or DATABASE

    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)

    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row

    return connection


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                expense_date TEXT NOT NULL,
                notes TEXT DEFAULT ''
            )
        """)


@app.route("/")
def index():
    category = request.args.get("category", "").strip()
    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()

    query = "SELECT * FROM expenses WHERE 1=1"
    params = []

    if category:
        query += " AND category = ?"
        params.append(category)

    if start_date:
        query += " AND expense_date >= ?"
        params.append(start_date)

    if end_date:
        query += " AND expense_date <= ?"
        params.append(end_date)

    query += " ORDER BY expense_date DESC, id DESC"

    with get_db() as db:
        expenses = db.execute(query, params).fetchall()

        total = sum(float(row["amount"]) for row in expenses)

        category_totals = db.execute("""
            SELECT category, SUM(amount) AS total
            FROM expenses
            GROUP BY category
            ORDER BY total DESC
        """).fetchall()

    return render_template(
        "index.html",
        expenses=expenses,
        total=total,
        category_totals=category_totals,
        selected_category=category,
        start_date=start_date,
        end_date=end_date,
        today=date.today().isoformat()
    )


@app.route("/add", methods=["POST"])
def add_expense():
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "").strip()
    amount_text = request.form.get("amount", "").strip()
    expense_date = request.form.get("expense_date", "").strip()
    notes = request.form.get("notes", "").strip()

    if not title or not category or not amount_text or not expense_date:
        flash("Please complete all required fields.", "error")
        return redirect(url_for("index"))

    try:
        amount = float(amount_text)
        if amount <= 0:
            raise ValueError
    except ValueError:
        flash("Enter a valid amount greater than zero.", "error")
        return redirect(url_for("index"))

    try:
        date.fromisoformat(expense_date)
    except ValueError:
        flash("Enter a valid expense date.", "error")
        return redirect(url_for("index"))

    with get_db() as db:
        db.execute("""
            INSERT INTO expenses
            (title, amount, category, expense_date, notes)
            VALUES (?, ?, ?, ?, ?)
        """, (title, amount, category, expense_date, notes))

    flash("Expense added successfully!", "success")
    return redirect(url_for("index"))


@app.route("/edit/<int:expense_id>", methods=["GET", "POST"])
def edit_expense(expense_id):
    with get_db() as db:
        expense = db.execute(
            "SELECT * FROM expenses WHERE id = ?",
            (expense_id,)
        ).fetchone()

        if expense is None:
            flash("Expense not found.", "error")
            return redirect(url_for("index"))

        if request.method == "POST":
            title = request.form.get("title", "").strip()
            category = request.form.get("category", "").strip()
            amount_text = request.form.get("amount", "").strip()
            expense_date = request.form.get("expense_date", "").strip()
            notes = request.form.get("notes", "").strip()

            if not title or not category or not amount_text or not expense_date:
                flash("Please complete all required fields.", "error")
                return redirect(url_for("edit_expense", expense_id=expense_id))

            try:
                amount = float(amount_text)
                if amount <= 0:
                    raise ValueError
                date.fromisoformat(expense_date)
            except ValueError:
                flash("Enter a valid amount and date.", "error")
                return redirect(url_for("edit_expense", expense_id=expense_id))

            db.execute("""
                UPDATE expenses
                SET title = ?, amount = ?, category = ?,
                    expense_date = ?, notes = ?
                WHERE id = ?
            """, (title, amount, category, expense_date, notes, expense_id))

            flash("Expense updated successfully!", "success")
            return redirect(url_for("index"))

    return render_template("edit.html", expense=expense)


@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    with get_db() as db:
        db.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))

    flash("Expense deleted.", "success")
    return redirect(url_for("index"))


@app.route("/export")
def export_csv():
    with get_db() as db:
        expenses = db.execute("""
            SELECT title, amount, category, expense_date, notes
            FROM expenses
            ORDER BY expense_date DESC
        """).fetchall()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Title", "Amount", "Category", "Date", "Notes"])

    for expense in expenses:
        writer.writerow([
            expense["title"],
            expense["amount"],
            expense["category"],
            expense["expense_date"],
            expense["notes"]
        ])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=expenses.csv"}
    )


@app.route("/health")
def health():
    return jsonify({"status": "healthy"})


init_db()


if __name__ == "__main__":
    app.run(debug=True)