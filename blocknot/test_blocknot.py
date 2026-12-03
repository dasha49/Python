import tempfile
import unittest
from pathlib import Path

from blocknot import Condition, Inventory, Item, report_text


BASE_DIR = Path(__file__).parent
GOLDEN = (BASE_DIR / "golden_master.txt").read_text(encoding="utf-8").rstrip("\n")


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.inventory = Inventory.load_from_csv(BASE_DIR / "barakhlo.csv")

    def test_golden_master_report_is_unchanged(self):
        self.assertEqual(report_text(self.inventory), GOLDEN)

    def test_loading_twice_does_not_duplicate_items(self):
        first = Inventory.load_from_csv(BASE_DIR / "barakhlo.csv")
        second = Inventory.load_from_csv(BASE_DIR / "barakhlo.csv")
        self.assertEqual(len(first.items), 7)
        self.assertEqual(len(second.items), 7)
        self.assertEqual(first.total_inventory_value(), second.total_inventory_value())

    def test_item_value_respects_condition(self):
        used = Item("A", "tools", 3, 10, Condition.USED, "garage")
        broken = Item("B", "tools", 3, 10, Condition.BROKEN, "garage")
        self.assertEqual(used.total_value(), 21)
        self.assertEqual(broken.total_value(), 6)

    def test_duplicate_name_is_rejected(self):
        item = Item("Test", "tools", 1, 10, Condition.NEW, "garage")
        self.inventory.add_item(item)
        with self.assertRaises(ValueError):
            self.inventory.add_item(item)

    def test_remove_item(self):
        self.assertTrue(self.inventory.remove_item("Гаечний ключ"))
        self.assertFalse(self.inventory.remove_item("Немає такого"))
        self.assertEqual(len(self.inventory.items), 6)

    def test_filter_and_category_search(self):
        self.assertEqual(len(self.inventory.find_by_category("інструменти")), 3)
        self.assertEqual(len(self.inventory.filter_items(location="гараж")), 3)

    def test_sort_by_category_then_value(self):
        ordered = self.inventory.sorted_items(order=True)
        expected = sorted(self.inventory.items, key=lambda item: (item.category, item.value))
        self.assertEqual(ordered, expected)

    def test_csv_round_trip_preserves_items_and_report(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "roundtrip.csv"
            self.inventory.save_to_csv(path)
            loaded = Inventory.load_from_csv(path)
            self.assertEqual(loaded.items, self.inventory.items)
            self.assertEqual(report_text(loaded), GOLDEN)

    def test_export_summary_counts_quantity_by_category(self):
        summary = self.inventory.export_summary()
        self.assertIn("інструменти: 11", summary)
        self.assertIn("електроніка: 5", summary)
        self.assertIn("металобрухт: 13", summary)


if __name__ == "__main__":
    unittest.main()
