
import pytest

from src.lexer import tokenize, LexerError


def test_variable_declaration():
    tokens = tokenize("Integer age = 21;")

    assert [token.type for token in tokens] == [
        "INTEGER",
        "IDENTIFIER",
        "ASSIGN",
        "INTEGER_LITERAL",
        "SEMICOLON",
        "EOF",
    ]


def test_float_literal():
    tokens = tokenize("Float price = 99.5;")

    assert tokens[3].type == "FLOAT_LITERAL"
    assert tokens[3].value == "99.5"


def test_keywords():
    tokens = tokenize("if else for do while return function")

    assert [token.type for token in tokens[:-1]] == [
        "IF", "ELSE", "FOR", "DO",
        "WHILE", "RETURN", "FUNCTION"
    ]


def test_comparison_and_logical_operators():
    tokens = tokenize("age >= 18 && age != 20")

    assert [token.type for token in tokens[:-1]] == [
        "IDENTIFIER",
        "GREATER_EQUAL",
        "INTEGER_LITERAL",
        "AND",
        "IDENTIFIER",
        "NOT_EQUAL",
        "INTEGER_LITERAL",
    ]


def test_string_literal():
    tokens = tokenize('String name = "Elisha";')

    assert tokens[3].type == "STRING_LITERAL"
    assert tokens[3].value == '"Elisha"'


def test_escaped_quote():
    tokens = tokenize(r'String message = "Hello \"Zara\"";')

    assert tokens[3].type == "STRING_LITERAL"


def test_comments_are_ignored():
    tokens = tokenize("// This is a comment\nInteger age = 21;")

    assert [token.type for token in tokens] == [
        "INTEGER",
        "IDENTIFIER",
        "ASSIGN",
        "INTEGER_LITERAL",
        "SEMICOLON",
        "EOF",
    ]


def test_line_tracking():
    tokens = tokenize("Integer age = 21;\nFloat price = 9.5;")

    assert tokens[5].type == "FLOAT"
    assert tokens[5].line == 2


def test_invalid_character():
    with pytest.raises(LexerError):
        tokenize("Integer age = 21 @;")


def test_eof_token():
    tokens = tokenize("Integer age = 21;")

    assert tokens[-1].type == "EOF"

from src.recursive_parser import parse, ParserError


def test_parser_variable_declaration():
    tree = parse("Integer age = 21;")

    assert len(tree.declarations) == 1
    assert tree.declarations[0].name == "age"


def test_parser_operator_precedence():
    tree = parse("Integer total = 10 + 5 * 2;")

    expression = tree.declarations[0].initializer

    assert expression.operator == "+"
    assert expression.right.operator == "*"


def test_parser_function():
    tree = parse(
        "function add(Integer a, Integer b) { "
        "return a + b; }"
    )

    function = tree.declarations[0]

    assert function.name == "add"
    assert len(function.parameters) == 2


def test_parser_if_else():
    tree = parse(
        "if (age >= 18) { age = 20; } "
        "else { age = 17; }"
    )

    statement = tree.declarations[0]

    assert statement.then_branch is not None
    assert statement.else_branch is not None


def test_parser_for_loop():
    tree = parse(
        "for (Integer i = 0; i < 5; i = i + 1) "
        "{ Integer x = i; }"
    )

    assert tree.declarations[0].initializer.name == "i"


def test_parser_do_while():
    tree = parse(
        "do { age = age + 1; } while (age < 20);"
    )

    assert tree.declarations[0].condition is not None


def test_parser_array():
    tree = parse("Array marks = [70, 80, 90];")

    array = tree.declarations[0].initializer

    assert len(array.elements) == 3


def test_parser_function_call():
    tree = parse("Integer result = add(10, 20);")

    call = tree.declarations[0].initializer

    assert call.name == "add"
    assert len(call.arguments) == 2


def test_parser_missing_semicolon():
    with pytest.raises(ParserError):
        parse("Integer age = 21")


def test_parser_missing_closing_brace():
    with pytest.raises(ParserError):
        parse("if (age > 18) { age = 20;")
