"""Synthetic edge cases for financial calculations; no BankSim file required."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from process_transactions import aggregate_transactions
import financial_tools

class FinancialEdgeCases(unittest.TestCase):
    def setUp(self):
        df = pd.DataFrame({
            "customer": ["c1", "c1", "c2", "c2"],
            "category": ["food", "travel", "food", "travel"],
            "amount": [10.0, 20.0, 30.0, 40.0],
        })
        self.aggregated = aggregate_transactions(df)
        self.stub = patch.object(financial_tools, "_aggregated", return_value=self.aggregated)
        self.stub.start()
        self.addCleanup(self.stub.stop)

    def test_customer_totals_are_isolated(self):
        a = financial_tools.get_customer_spending("c1")
        b = financial_tools.get_customer_spending("c2")
        self.assertEqual(a["total_spending"], 30.0)
        self.assertEqual(b["total_spending"], 70.0)
        self.assertEqual(len(a["categories"]), 2)

    def test_trimmed_customer_identifier(self):
        self.assertEqual(financial_tools.get_customer_spending(" c1 ")["customer_id"], "c1")

    def test_unknown_customer_rejected(self):
        with self.assertRaisesRegex(ValueError, "Customer ID not found"):
            financial_tools.get_customer_spending("unknown")

    def test_blank_customer_rejected(self):
        with self.assertRaisesRegex(ValueError, "must not be blank"):
            financial_tools.get_customer_spending("  ")

    def test_category_sums_across_customers(self):
        summary = financial_tools.summarize_category("food")
        self.assertEqual(summary["transactions"], 2)
        self.assertEqual(summary["total_spending"], 40.0)
        self.assertEqual(summary["customer_count"], 2)

    def test_unknown_category_rejected(self):
        with self.assertRaisesRegex(ValueError, "Category not found"):
            financial_tools.summarize_category("unknown")

    def test_blank_category_rejected(self):
        with self.assertRaisesRegex(ValueError, "must not be blank"):
            financial_tools.summarize_category(" ")

if __name__ == "__main__":
    unittest.main()
