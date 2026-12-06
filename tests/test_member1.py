# Tests for Member 1's phases
import unittest
from src.symbol_table import SymbolTable


class TestSymbolTable(unittest.TestCase):

    def setUp(self):
        self.table = SymbolTable()

    def test_add_valid_symbol(self):
        self.table.add("age", "Integer", 21)

        self.assertEqual(
            self.table.symbols["age"],
            {"type": "Integer", "value": 21}
        )

    def test_add_invalid_data_type(self):
        with self.assertRaises(ValueError):
            self.table.add("active", "Boolean", True)

    def test_add_duplicate_symbol(self):
        self.table.add("age", "Integer", 21)

        with self.assertRaises(ValueError):
            self.table.add("age", "Integer", 25)

    def test_search_existing_symbol(self):
        self.table.add("age", "Integer", 21)

        self.assertTrue(self.table.search("age"))

    def test_search_missing_symbol(self):
        self.assertFalse(self.table.search("salary"))
        
    def test_retrieve_existing_symbol(self):
        self.table.add("age", "Integer", 21)

        result = self.table.retrieve("age")

        self.assertEqual(result, {"type": "Integer", "value": 21})

    def test_retrieve_missing_symbol(self):
        with self.assertRaises(KeyError):
            
         self.table.retrieve("salary")
         
    def test_update_existing_symbol(self):
        self.table.add("age", "Integer", 21)
        self.table.update("age", 22)

        self.assertEqual(
            self.table.retrieve("age"),
            {"type": "Integer", "value": 22}
        )

    def test_update_missing_symbol(self):
        with self.assertRaises(KeyError):
            self.table.update("salary", 50000)
            
    def test_add_all_supported_data_types(self):
        self.table.add("age", "Integer", 21)
        self.table.add("price", "Float", 99.5)
        self.table.add("name", "String", "Wycliff")
        self.table.add("marks", "Array", [70, 80, 90])
        self.table.add("history", "Stack", [])

        self.assertEqual(len(self.table.symbols), 5)
if __name__ == "__main__":
    unittest.main()