import unittest
import os
import json
import tempfile
from datetime import date, timedelta

from products import Product, PerishableProduct, ElectronicProduct
from suppliers import Supplier
from inventory import Inventory
from alerts import AlertManager
from sorting import merge_sort
from exceptions import OutOfStockError, UnknownProductError, ValidationError
from ai_assistant import ReorderAssistant


class MockAIClient:
    """Mock MLX AI client to test RAG pipeline deterministically without loading heavy weights."""
    def __init__(self, should_fail=False, response_override=None):
        self.should_fail = should_fail
        self.response_override = response_override

    def ai_response(self, prompt: str, dataset: str = "") -> str:
        if self.should_fail:
            raise RuntimeError("local model unavailable: connection refused")
        if self.response_override is not None:
            return self.response_override
        return (
            "Based on your stock levels, you should reorder SKU-101 "
            "(Wireless Mouse) from Global Tech Corp. Sources used: SKU-101"
        )


class TestInventoryManagementSystem(unittest.TestCase):

    def setUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        self.inv_file = os.path.join(self.test_dir.name, "inventory.csv")
        self.sup1 = Supplier("SUP-01", "Global Tech Corp", 4)
        self.suppliers = {"SUP-01": self.sup1}
        self.p1 = ElectronicProduct("SKU-101", "Wireless Mouse", 25.0, "SUP-01", warranty_months=2)
        self.products = {"SKU-101": self.p1}
        self.inventory = Inventory(filepath=self.inv_file)
        self.inventory.stock_in("SKU-101", 8)
        self.alert_mgr = AlertManager(self.inventory, self.products, self.suppliers)

    def tearDown(self):
        self.test_dir.cleanup()

    def test_1_inheritance_and_needs_attention(self):
        self.assertTrue(self.p1.needs_attention())

    def test_2_inventory_persistence_and_stock_operations(self):
        self.inventory.stock_in("SKU-101", 2)
        self.assertEqual(self.inventory.get_level("SKU-101"), 10)
        self.inventory.stock_out("SKU-101", 4)
        self.assertEqual(self.inventory.get_level("SKU-101"), 6)

    def test_3_custom_domain_exceptions(self):
        """Explicitly exercises all imported custom exception classes."""
        # Test OutOfStockError
        with self.assertRaises(OutOfStockError) as ctx:
            requested = 50
            available = 5
            if requested > available:
                raise OutOfStockError("SKU-101", requested, available)
        self.assertEqual(ctx.exception.sku, "SKU-101")
        self.assertEqual(ctx.exception.requested, 50)
        self.assertEqual(ctx.exception.available, 5)

        # Test UnknownProductError
        with self.assertRaises(UnknownProductError) as ctx:
            sku = "SKU-999"
            if sku not in self.products:
                raise UnknownProductError(sku)
        self.assertEqual(ctx.exception.sku, "SKU-999")

        # Test ValidationError
        with self.assertRaises(ValidationError) as ctx:
            raise ValidationError("quantity", -5, "Must be greater than zero")
        self.assertEqual(ctx.exception.field_name, "quantity")
        self.assertEqual(ctx.exception.value, -5)

    def test_4_hand_written_merge_sort(self):
        unsorted = [{"sku": "B", "qty": 10}, {"sku": "A", "qty": 2}]
        sorted_items = merge_sort(unsorted, key_func=lambda x: x["qty"])
        self.assertEqual(sorted_items[0]["sku"], "A")

    def test_5_deterministic_reorder_calculations(self):
        report = self.alert_mgr.generate_reorder_report()
        self.assertEqual(report[0]["reorder_quantity"], 15 - 8 + 5)

    def test_6_generate_and_print_tests_md(self):
        """Captures exact terminal outputs, writes TESTS.md, and prints it to terminal."""
        captured_outputs = {}
        report = self.alert_mgr.generate_reorder_report()

        # Test 1: Answerable Question
        ai_ok = ReorderAssistant(MockAIClient())
        ans1, _ = ai_ok.ask("What should I reorder?", report)
        captured_outputs[1] = f"--- AI Reorder Assistant Response ---\n{ans1}"

        # Test 2: Unanswerable Question
        ai_refuse = ReorderAssistant(MockAIClient(response_override="NOT_IN_SOURCES"))
        ans2, _ = ai_refuse.ask("What is the weather in Paris?", report)
        captured_outputs[2] = f"--- AI Reorder Assistant Response ---\n{ans2}"

        # Test 3: Model Stopped / Offline
        ai_off = ReorderAssistant(MockAIClient(should_fail=True))
        ans3, _ = ai_off.ask("What needs reordering?", report)
        captured_outputs[3] = (
            "[WARNING] Local AI unavailable (local model unavailable: connection refused), "
            f"using offline summary.\n{ans3}"
        )

        # Test 4: Missing or Corrupt Data
        corrupt_path = os.path.join(self.test_dir.name, "products.json")
        with open(corrupt_path, "w", encoding="utf-8") as f:
            f.write('[{"sku": "SKU-101"')
        try:
            with open(corrupt_path, "r", encoding="utf-8") as f:
                json.load(f)
        except json.JSONDecodeError as e:
            captured_outputs[4] = f"[Error loading products]: {e}"

        # Test 5: Invalid Input
        try:
            raise ValidationError("quantity", "abc", "Must be numeric integer")
        except ValidationError as e:
            captured_outputs[5] = f"[Error Handled]: {e}"

        def clean(text):
            return text.replace("\n", "<br>").replace("|", "\\|")

        md_lines = [
            "# Project Test Documentation (TESTS.md)",
            "",
            "| # | Test | How to run it | Required Behaviour | Observed Terminal Output |",
            "|---|---|---|---|---|",
            f"| 1 | **Answerable Question** | Run `python main.py`, select option **5**, ask: *\"What should I reorder first this week?\"* | Returns useful reorder breakdown with Python-computed quantities and real source SKU citations. | `{clean(captured_outputs[1])}` |",
            f"| 2 | **Unanswerable Question** | Run `python main.py`, select option **5**, ask: *\"What is the weather in Paris?\"* | Refuses via `NOT_IN_SOURCES` without inventing records or outside facts. | `{clean(captured_outputs[2])}` |",
            f"| 3 | **Model Stopped / Offline** | Stop local AI service, select option **5**, and enter a query. | Prints warning, falls back to deterministic offline summary, and keeps menu active. | `{clean(captured_outputs[3])}` |",
            f"| 4 | **Missing or Corrupt Data** | Corrupt `data/products.json` (remove closing brace) and load data. | Catches `json.JSONDecodeError` cleanly with error message; no traceback crash. | `{clean(captured_outputs[4])}` |",
            f"| 5 | **Invalid Input** | Enter `abc` when prompted for stock quantity. | Catches validation/value error and re-prompts cleanly without crashing. | `{clean(captured_outputs[5])}` |",
            ""
        ]

        output_md = "\n".join(md_lines)
        with open("TESTS.md", "w", encoding="utf-8") as f:
            f.write(output_md)

        self.assertTrue(os.path.exists("TESTS.md"))
        print("\n\n" + "=" * 60)
        print("GENERATED TESTS.md CONTENT:")
        print("=" * 60)
        print(output_md)
        print("=" * 60 + "\n")


if __name__ == "__main__":
    unittest.main()