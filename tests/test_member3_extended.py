
import pytest

from src.bottom_up_parser import parse, SLRParserError


VALID_PROGRAMS = [
    "Array marks = [70, 80, 90];",
    "Array marks = [];",
    "function greet() { return; }",
    "function add(Integer a, Integer b) { return a + b; }",
    "Integer result = add(10, 20);",
    "Integer age = 20; age = 21;",
    "if (age > 18) { Integer status = 1; }",
    """
    if (age >= 18) {
        Integer status = 1;
    } else {
        Integer status = 0;
    }
    """,
    """
    for (Integer i = 0; i < 10; i = i + 1) {
        Integer result = i * 2;
    }
    """,
    """
    do {
        age = age + 1;
    } while (age < 25);
    """,
    """
    function calculate(Integer x) {
        return x * 2;
    }
    """,
    """
    if (true) {
        if (false) {
            Integer value = 10;
        }
    }
    """,
    "Integer result = calculate(10, 20, 30);",
]


INVALID_PROGRAMS = [
    "Integer age = ;",
    "Boolean result = 10 > ;",
    "Integer x = (10 + 5;",
    "Boolean flag = true && ;",
]


@pytest.mark.parametrize("source", VALID_PROGRAMS)
def test_extended_valid_programs(source):
    tree = parse(source)
    assert tree.symbol == "Program"


@pytest.mark.parametrize("source", INVALID_PROGRAMS)
def test_extended_invalid_programs(source):
    with pytest.raises(SLRParserError):
        parse(source)
