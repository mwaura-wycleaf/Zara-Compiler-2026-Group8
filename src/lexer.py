"""Zara lexer (Week 2).

Turns Zara source text into a list of tokens, following section 3 of
docs/grammar.md. Lexical errors do not stop scanning: they are recorded in
Lexer.errors and an ERROR token is emitted.
"""

import re
from dataclasses import dataclass
from enum import Enum, auto


class TokenType(Enum):
    # Keywords
    KW_INT = auto()
    KW_FLOAT = auto()
    KW_STRING = auto()
    KW_ARRAY = auto()
    KW_STACK = auto()
    KW_VOID = auto()
    KW_IF = auto()
    KW_ELSE = auto()
    KW_DO = auto()
    KW_WHILE = auto()
    KW_FOR = auto()
    KW_RETURN = auto()
    KW_CLASS = auto()
    KW_EXTENDS = auto()
    KW_NEW = auto()

    # Literals and identifiers
    INT_LIT = auto()
    FLOAT_LIT = auto()
    STRING_LIT = auto()
    IDENT = auto()

    # Operators
    ASSIGN = auto()   # =
    EQ = auto()       # ==
    GT = auto()       # >
    LT = auto()       # <
    PLUS = auto()     # +
    MINUS = auto()    # -
    STAR = auto()     # *
    SLASH = auto()    # /

    # Delimiters
    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    LBRACKET = auto()
    RBRACKET = auto()
    SEMI = auto()
    COMMA = auto()
    DOT = auto()

    # Special
    EOF = auto()      # end of input
    ERROR = auto()    # text the lexer could not recognise


KEYWORDS = {
    "int": TokenType.KW_INT,
    "float": TokenType.KW_FLOAT,
    "string": TokenType.KW_STRING,
    "array": TokenType.KW_ARRAY,
    "stack": TokenType.KW_STACK,
    "void": TokenType.KW_VOID,
    "if": TokenType.KW_IF,
    "else": TokenType.KW_ELSE,
    "do": TokenType.KW_DO,
    "while": TokenType.KW_WHILE,
    "for": TokenType.KW_FOR,
    "return": TokenType.KW_RETURN,
    "class": TokenType.KW_CLASS,
    "extends": TokenType.KW_EXTENDS,
    "new": TokenType.KW_NEW,
}


@dataclass
class Token:
    type: TokenType
    lexeme: str
    line: int
    column: int


# Order matters: the first alternative that matches wins.
# Do not put capturing parentheses inside the patterns, because
# match.lastgroup must name the group that matched.
TOKEN_SPEC = [
    # Things the lexer skips
    ("COMMENT",    r"//[^\n]*"),
    ("NEWLINE",    r"\n"),
    ("SKIP",       r"[ \t\r]+"),
    # Literals (FLOAT before INT)
    ("FLOAT_LIT",  r"\d+\.\d+"),
    ("INT_LIT",    r"\d+"),
    ("STRING_LIT", r'"[^"\n]*"'),
    ("BAD_STRING", r'"[^"\n]*'),            # opening quote never closed
    # Identifiers (keywords are checked afterwards)
    ("IDENT",      r"[A-Za-z_][A-Za-z0-9_]*"),
    # Operators (EQ before ASSIGN)
    ("EQ",         r"=="),
    ("ASSIGN",     r"="),
    ("GT",         r">"),
    ("LT",         r"<"),
    ("PLUS",       r"\+"),
    ("MINUS",      r"-"),
    ("STAR",       r"\*"),
    ("SLASH",      r"/"),
    # Delimiters
    ("LPAREN",     r"\("),
    ("RPAREN",     r"\)"),
    ("LBRACE",     r"\{"),
    ("RBRACE",     r"\}"),
    ("LBRACKET",   r"\["),
    ("RBRACKET",   r"\]"),
    ("SEMI",       r";"),
    ("COMMA",      r","),
    ("DOT",        r"\."),
    # Anything else is a lexical error
    ("MISMATCH",   r"."),
]

MASTER_RE = re.compile(
    "|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPEC)
)


class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.errors: list[str] = []

    def tokenize(self) -> list[Token]:
        tokens: list[Token] = []
        line = 1
        line_start = 0   # index in source where the current line begins

        for match in MASTER_RE.finditer(self.source):
            kind = match.lastgroup
            lexeme = match.group()
            column = match.start() - line_start + 1

            if kind == "NEWLINE":
                line += 1
                line_start = match.end()
            elif kind in ("SKIP", "COMMENT"):
                continue
            elif kind == "IDENT":
                token_type = KEYWORDS.get(lexeme, TokenType.IDENT)
                tokens.append(Token(token_type, lexeme, line, column))
            elif kind == "BAD_STRING":
                self._error(f"unterminated string {lexeme}", line, column)
                tokens.append(Token(TokenType.ERROR, lexeme, line, column))
            elif kind == "MISMATCH":
                self._error(f"illegal character {lexeme!r}", line, column)
                tokens.append(Token(TokenType.ERROR, lexeme, line, column))
            else:
                # The group name equals the TokenType name, e.g. "SEMI"
                tokens.append(Token(TokenType[kind], lexeme, line, column))

        eof_column = len(self.source) - line_start + 1
        tokens.append(Token(TokenType.EOF, "", line, eof_column))
        return tokens

    def _error(self, message: str, line: int, column: int) -> None:
        self.errors.append(
            f"Lexical error at line {line}, column {column}: {message}"
        )


def tokenize(source: str):
    """Convenience helper: returns (tokens, errors)."""
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    return tokens, lexer.errors


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as f:
            source = f.read()
    else:
        source = 'int x = 5;\nfloat y = 2.5 @ 3;  // note\nstring s = "oops;\n'

    lexer = Lexer(source)
    for tok in lexer.tokenize():
        print(f"{tok.line}:{tok.column:<3} {tok.type.name:<10} {tok.lexeme!r}")
    if lexer.errors:
        print()
        for err in lexer.errors:
            print(err)