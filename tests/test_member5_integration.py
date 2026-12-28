import pytest

from src.recursive_parser import parse
from src.semantic_analyzer import SemanticAnalyzer, SemanticError


def test_valid_program():
    source = """
    Integer age = 20;
    Float price = 99.5;
    Boolean active = true;

    function add(Integer a, Integer b) {
        return a + b;
    }

    Integer result = add(10, 20);
    """

    program = parse(source)
    analyzer = SemanticAnalyzer()

    assert analyzer.analyze(program) is True


def test_undeclared_variable_in_program():
    source = """
    Integer result = unknown + 10;
    """

    program = parse(source)
    analyzer = SemanticAnalyzer()

    with pytest.raises(SemanticError):
        analyzer.analyze(program)


def test_incompatible_assignment_in_program():
    source = """
    Integer age = 20;
    age = "twenty";
    """

    program = parse(source)
    analyzer = SemanticAnalyzer()

    with pytest.raises(SemanticError):
        analyzer.analyze(program)


def test_invalid_if_condition_in_program():
    source = """
    Integer age = 20;

    if (age) {
        Integer status = 1;
    }
    """

    program = parse(source)
    analyzer = SemanticAnalyzer()

    with pytest.raises(SemanticError):
        analyzer.analyze(program)


def test_valid_nested_scope_in_program():
    source = """
    Integer age = 20;

    if (age > 18) {
        Integer status = 1;
    }
    """

    program = parse(source)
    analyzer = SemanticAnalyzer()

    assert analyzer.analyze(program) is True