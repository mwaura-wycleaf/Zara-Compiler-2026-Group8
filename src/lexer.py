
import re
from dataclasses import dataclass


@dataclass
class Token:
    type: str
    value: str
    line: int
    column: int

    def __repr__(self):
        return (
            f"Token({self.type}, {self.value!r}, "
            f"line={self.line}, column={self.column})"
        )


class LexerError(Exception):
    pass


class Lexer:
    KEYWORDS = {
        "Integer": "INTEGER",
        "Float": "FLOAT",
        "String": "STRING",
        "Boolean": "BOOLEAN",
        "Array": "ARRAY",
        "Stack": "STACK",
        "function": "FUNCTION",
        "if": "IF",
        "else": "ELSE",
        "for": "FOR",
        "do": "DO",
        "while": "WHILE",
        "return": "RETURN",
        "true": "TRUE",
        "false": "FALSE",
    }

    TOKEN_SPECIFICATION = [
        ("COMMENT",       r"//[^\n]*"),
        ("WHITESPACE",    r"[ \t\r]+"),
        ("NEWLINE",       r"\n"),
        ("FLOAT_LITERAL", r"\d+\.\d+"),
        ("INTEGER_LITERAL", r"\d+"),
        ("STRING_LITERAL", r'"(?:\\[^\r\n]|[^"\\\r\n])*"'),
        ("IDENTIFIER",    r"[A-Za-z_][A-Za-z0-9_]*"),
        ("EQUAL",         r"=="),
        ("NOT_EQUAL",     r"!="),
        ("LESS_EQUAL",    r"<="),
        ("GREATER_EQUAL", r">="),
        ("AND",           r"&&"),
        ("OR",            r"\|\|"),
        ("ASSIGN",        r"="),
        ("PLUS",          r"\+"),
        ("MINUS",         r"-"),
        ("MULTIPLY",      r"\*"),
        ("DIVIDE",        r"/"),
        ("MODULO",        r"%"),
        ("LESS",          r"<"),
        ("GREATER",       r">"),
        ("NOT",           r"!"),
        ("LEFT_PAREN",    r"\("),
        ("RIGHT_PAREN",   r"\)"),
        ("LEFT_BRACE",    r"\{"),
        ("RIGHT_BRACE",   r"\}"),
        ("LEFT_BRACKET",  r"\["),
        ("RIGHT_BRACKET", r"\]"),
        ("SEMICOLON",     r";"),
        ("COMMA",         r","),
    ]

    def __init__(self, source_code):
        self.source = source_code
        self.tokens = []
        self.line = 1
        self.column = 1

        pattern = "|".join(
            f"(?P<{name}>{regex})"
            for name, regex in self.TOKEN_SPECIFICATION
        )
        self.pattern = re.compile(pattern)

    def tokenize(self):
        position = 0

        while position < len(self.source):
            match = self.pattern.match(self.source, position)

            if not match:
                character = self.source[position]
                raise LexerError(
                    f"Unexpected character {character!r} "
                    f"at line {self.line}, column {self.column}"
                )

            token_type = match.lastgroup
            value = match.group()
            token_line = self.line
            token_column = self.column

            if token_type == "NEWLINE":
                self.line += 1
                self.column = 1

            elif token_type in ("WHITESPACE", "COMMENT"):
                self.column += len(value)

            else:
                if token_type == "IDENTIFIER":
                    token_type = self.KEYWORDS.get(
                        value, "IDENTIFIER"
                    )

                self.tokens.append(
                    Token(
                        token_type,
                        value,
                        token_line,
                        token_column
                    )
                )
                self.column += len(value)

            position = match.end()

        self.tokens.append(
            Token("EOF", "", self.line, self.column)
        )

        return self.tokens


def tokenize(source_code):
    return Lexer(source_code).tokenize()
