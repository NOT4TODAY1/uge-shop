import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import app as shop
from init_db import init_db
from werkzeug.security import check_password_hash


class ShopTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        self.db_patch = patch.object(
            shop, "DB",
            str(Path(self.tmp.name) / "test.db")
        )
        self.db_patch.start()
        self.addCleanup(self.db_patch.stop)

        shop.app.config["TESTING"] = True
        init_db()
        self.client = shop.app.test_client()

        with shop.db() as con:
            con.execute(
                "INSERT INTO products(name, price) VALUES (?, ?)",
                ("Laptop", 900)
            )

    def test_products(self):
        response = self.client.get("/products")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json[0]["name"], "Laptop")

    def test_register(self):
        response = self.client.post(
            "/register",
            data={"user": "alice", "password": "TestPassword123"}
        )
        self.assertEqual(response.status_code, 200)

        with shop.db() as con:
            row = con.execute(
                "SELECT pwd FROM users WHERE name = ?",
                ("alice",)
            ).fetchone()

        self.assertNotEqual(row["pwd"], "TestPassword123")
        self.assertTrue(
            check_password_hash(row["pwd"], "TestPassword123")
        )

    def test_sql_injection(self):
        response = self.client.get(
            "/products",
            query_string={"q": "' OR 1=1 --"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, [])

    def test_payment_without_secret(self):
        with patch.object(shop, "PAYMENT_API_TOKEN", None):
            response = self.client.post("/pay", json={"amount": 10})
            self.assertEqual(response.status_code, 503)

    def test_payment_tls(self):
        with patch.object(shop, "PAYMENT_API_TOKEN", "test-token"):
            with patch.object(shop.requests, "post") as mocked:
                mocked.return_value = Mock(
                    text="ok", status_code=200
                )
                response = self.client.post(
                    "/pay", json={"amount": 10}
                )
                self.assertEqual(response.status_code, 200)
                self.assertTrue(mocked.call_args.kwargs["verify"])
                self.assertEqual(mocked.call_args.kwargs["timeout"], 5)

    def test_not_found(self):
        response = self.client.get("/nonexistent")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main(verbosity=2)
