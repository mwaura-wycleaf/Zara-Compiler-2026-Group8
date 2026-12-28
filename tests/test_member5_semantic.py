
import pytest

from src.recursive_parser import parse
from src.semantic_analyzer import SemanticAnalyzer, SemanticError


def check(source):
    return SemanticAnalyzer().analyze(parse(source))


def test_valid_integer_declaration():
    assert check("Integer age = 21;") is True


def test_valid_float_widening():
    assert check("Float price = 10;") is True


def test_valid_string_declaration():
    assert check('String name = "Elisha";') is True


def test_valid_boolean_declaration():
    assert check("Boolean active = true;") is True


def test_undeclared_variable():
    with pytest.raises(SemanticError, match="not declared"):
        check("Integer result = salary + 10;")


def test_duplicate_variable():
    with pytest.raises(SemanticError, match="already exists"):
        check("Integer age = 20; Integer age = 25;")


def test_assignment_type_mismatch():
    with pytest.raises(SemanticError, match="Type mismatch"):
        check('Integer age = 20; age = "hello";')


def test_valid_assignment():
    assert check("Integer age = 20; age = 25;") is True


def test_valid_arithmetic():
    assert check("Integer result = 10 + 5 * 2;") is True


def test_invalid_arithmetic():
    with pytest.raises(SemanticError, match="numeric operands"):
        check('Integer result = "hello" - 5;')


def test_valid_if_condition():
    assert check("if (10 > 5) { Integer result = 1; }") is True


def test_invalid_if_condition():
    with pytest.raises(SemanticError, match="if condition"):
        check("if (10) { Integer result = 1; }")


def test_valid_function_call():
    source = """
    function add(Integer a, Integer b) {
        return a + b;
    }
    Integer result = add(10, 20);
    """
    assert check(source) is True


def test_function_wrong_argument_count():
    source = """
    function add(Integer a, Integer b) {
        return a + b;
    }
    Integer result = add(10);
    """
    with pytest.raises(SemanticError, match="expects 2 arguments"):
        check(source)


def test_function_wrong_argument_type():
    source = """
    function add(Integer a, Integer b) {
        return a + b;
    }
    Integer result = add("hello", 20);
    """
    with pytest.raises(SemanticError, match="Type mismatch"):
        check(source)


def test_function_undeclared():
    with pytest.raises(SemanticError, match="not declared"):
        check("Integer result = calculate(10);")


def test_return_outside_function():
    with pytest.raises(SemanticError, match="inside a function"):
        check("return 10;")


def test_nested_scope():
    source = """
    Integer age = 20;
    if (true) {
        Integer score = 90;
    }
    Integer result = age + 5;
    """
    assert check(source) is True


def test_inner_scope_variable_not_visible_outside():
    source = """
    if (true) {
        Integer score = 90;
    }
    Integer result = score;
    """
    with pytest.raises(SemanticError, match="not declared"):
        check(source)
