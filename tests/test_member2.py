# Tests for Member 2's phases
"""Tests for Member 2's phases (lexer for now). Run: pytest tests/"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from lexer import Lexer, TokenType, tokenize  # noqa: E402

T = TokenType


def types(source):
    tokens, _ = tokenize(source)
    return [t.type for t in tokens]


def test_simple_declaration():
    assert types("int x = 5;") == [
        T.KW_INT, T.IDENT, T.ASSIGN, T.INT_LIT, T.SEMI, T.EOF
    ]


def test_expression_from_notes():
    src = "float price = 2.5 * (a + 1);"
    toks, errs = tokenize(src)
    assert not errs
    assert [t.type for t in toks] == [
        T.KW_FLOAT, T.IDENT, T.ASSIGN, T.FLOAT_LIT, T.STAR, T.LPAREN,
        T.IDENT, T.PLUS, T.INT_LIT, T.RPAREN, T.SEMI, T.EOF,
    ]
    assert len(toks) - 1 == 11          # 11 tokens, not counting EOF


def test_eq_before_assign():
    assert types("a == b") == [T.IDENT, T.EQ, T.IDENT, T.EOF]
    assert types("a = b") == [T.IDENT, T.ASSIGN, T.IDENT, T.EOF]


def test_float_is_one_token():
    toks, _ = tokenize("3.14")
    assert toks[0].type == T.FLOAT_LIT and toks[0].lexeme == "3.14"


def test_keyword_vs_identifier():
    assert types("while whiles") == [T.KW_WHILE, T.IDENT, T.EOF]


def test_all_operators():
    assert types("= == > < + - * /") == [
        T.ASSIGN, T.EQ, T.GT, T.LT, T.PLUS, T.MINUS, T.STAR, T.SLASH, T.EOF
    ]


def test_delimiters():
    assert types("(){}[];,.") == [
        T.LPAREN, T.RPAREN, T.LBRACE, T.RBRACE, T.LBRACKET, T.RBRACKET,
        T.SEMI, T.COMMA, T.DOT, T.EOF,
    ]


def test_string_literal():
    toks, errs = tokenize('string s = "Zara";')
    assert not errs
    assert toks[3].type == T.STRING_LIT and toks[3].lexeme == '"Zara"'


def test_comment_is_skipped():
    assert types("x = 4 / 2; // half") == [
        T.IDENT, T.ASSIGN, T.INT_LIT, T.SLASH, T.INT_LIT, T.SEMI, T.EOF
    ]


def test_line_and_column():
    toks, _ = tokenize("int x;\n  y = 1;")
    assert (toks[0].line, toks[0].column) == (1, 1)    # int
    y = next(t for t in toks if t.lexeme == "y")
    assert (y.line, y.column) == (2, 3)


def test_array_and_stack_declarations():
    assert types("array int nums[10]; stack float h;") == [
        T.KW_ARRAY, T.KW_INT, T.IDENT, T.LBRACKET, T.INT_LIT, T.RBRACKET,
        T.SEMI, T.KW_STACK, T.KW_FLOAT, T.IDENT, T.SEMI, T.EOF,
    ]


# ---- lexical errors ----

def test_illegal_character():
    toks, errs = tokenize("int x = 5 @ 3;")
    assert any(t.type == T.ERROR and t.lexeme == "@" for t in toks)
    assert len(errs) == 1 and "illegal character" in errs[0]


def test_scanning_continues_after_error():
    toks, errs = tokenize("@ int # x;")
    assert len(errs) == 2
    assert T.KW_INT in [t.type for t in toks]
    assert toks[-1].type == T.EOF


def test_unterminated_string():
    toks, errs = tokenize('string s = "hello;')
    assert any(t.type == T.ERROR for t in toks)
    assert len(errs) == 1 and "unterminated string" in errs[0]


def test_error_reports_position():
    _, errs = tokenize("int x;\nfloat y = 2.5 @ 3;")
    assert "line 2, column 15" in errs[0]


def test_empty_input():
    assert types("") == [T.EOF]


# ---- sample programs ----

def test_week1_sample_has_no_lexical_errors():
    path = os.path.join(os.path.dirname(__file__), "..", "samples", "week1.zara")
    with open(path, encoding="utf-8") as f:
        _, errs = tokenize(f.read())
    assert errs == []