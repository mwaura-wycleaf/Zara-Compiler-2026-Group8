
import pytest

from src.bottom_up_parser import parse, SLRParserError


def test_integer_declaration():
    result = parse("Integer age = 21;")
    assert result.symbol == "Program"


def test_float_declaration():
    result = parse("Float price = 10.5;")
    assert result.symbol == "Program"


def test_string_declaration():
    result = parse('String name = "Elisha";')
    assert result.symbol == "Program"


def test_declaration_without_initializer():
    result = parse("Integer age;")
    assert result.symbol == "Program"


def test_addition_expression():
    result = parse("Integer total = 10 + 5;")
    assert result.symbol == "Program"


def test_operator_precedence():
    result = parse("Integer total = 10 + 5 * 2;")
    assert result.symbol == "Program"


def test_multiple_declarations():
    result = parse("Integer age = 21; Float price = 10.5;")
    assert result.symbol == "Program"


def test_missing_semicolon():
    with pytest.raises(SLRParserError):
        parse("Integer age = 21")


def test_invalid_declaration():
    with pytest.raises(SLRParserError):
        parse("Integer = 21;")


def test_empty_program():
    result = parse("")
    assert result.symbol == "Program"