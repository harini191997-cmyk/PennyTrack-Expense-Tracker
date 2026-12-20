import os
import tempfile
import unittest
import sqlite3

from app import app


class ExpenseTrackerTests(unittest.TestCase):

    def setUp(self):
        # Create a temporary database for each test
        self.db_fd, self.db_path = tempfile.mkstemp()

        app.config["TESTING"] = True
        app.config["DATABASE_PATH"] = self.db_path

        self.client = app.test_client()

        connection = sqlite3.connect(self.db_path)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                expense_date TEXT NOT NULL,
                notes TEXT DEFAULT ''
            )
        """)

        connection.commit()
        connection.close()

    def tearDown(self):
        app.config.pop("DATABASE_PATH", None)
        os.close(self.db_fd)

        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_home_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_health_endpoint(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "healthy")

    def test_add_expense(self):
        response = self.client.post(
            "/add",
            data={
                "title": "Groceries",
                "amount": "500",
                "category": "Food",
                "expense_date": "2026-12-20",
                "notes": "Weekly shopping"
            },
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Groceries", response.data)

    def test_invalid_amount(self):
        response = self.client.post(
            "/add",
            data={
                "title": "Groceries",
                "amount": "-100",
                "category": "Food",
                "expense_date": "2026-12-20"
            },
            follow_redirects=True
        )

        self.assertIn(b"valid amount", response.data)

    def test_csv_export(self):
        response = self.client.get("/export")

        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response.content_type)


if __name__ == "__main__":
    unittest.main()