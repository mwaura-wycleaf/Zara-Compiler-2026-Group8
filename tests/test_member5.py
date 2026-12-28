
import pytest

from src.symbol_table import SymbolTable


def test_add_and_retrieve_symbol():
    table = SymbolTable()
    table.add("age", "Integer", 21)

    assert table.retrieve("age") == {
        "type": "Integer",
        "value": 21
    }


def test_reject_invalid_type():
    table = SymbolTable()

    with pytest.raises(ValueError):
        table.add("age", "Unknown")


def test_reject_duplicate_in_same_scope():
    table = SymbolTable()
    table.add("age", "Integer", 21)

    with pytest.raises(ValueError):
        table.add("age", "Integer", 25)


def test_boolean_is_supported():
    table = SymbolTable()
    table.add("active", "Boolean", True)

    assert table.retrieve("active")["type"] == "Boolean"


def test_nested_scope_lookup():
    table = SymbolTable()
    table.add("age", "Integer", 21)

    table.enter_scope()
    assert table.lookup("age")["value"] == 21


def test_nested_scope_shadowing():
    table = SymbolTable()
    table.add("age", "Integer", 21)

    table.enter_scope()
    table.add("age", "Integer", 30)

    assert table.lookup("age")["value"] == 30

    table.exit_scope()
    assert table.lookup("age")["value"] == 21


def test_inner_scope_symbol_disappears():
    table = SymbolTable()

    table.enter_scope()
    table.add("temporary", "Integer", 10)

    table.exit_scope()

    assert table.lookup("temporary") is None


def test_update_nearest_scope():
    table = SymbolTable()
    table.add("age", "Integer", 21)

    table.enter_scope()
    table.update("age", 25)

    assert table.lookup("age")["value"] == 25

    table.exit_scope()
    assert table.lookup("age")["value"] == 25


def test_cannot_exit_global_scope():
    table = SymbolTable()

    with pytest.raises(RuntimeError):
        table.exit_scope()
