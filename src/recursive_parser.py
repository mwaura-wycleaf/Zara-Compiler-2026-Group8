# Owner: Member 2
# Week 3: Recursive descent parser

"""Recursive descent parser for Zara (Week 3).

One method per grammar rule (see docs/grammar.md). Syntax errors are recorded
in Parser.errors and the parser recovers ("panic mode") so that several
errors can be reported in one run.
"""

from ast_nodes import (
    ArrayDecl, Assign, BinaryOp, Block, Call, ClassDecl, DoWhile, ExprStmt,
    FloatLiteral, For, FunctionDecl, Identifier, If, Index, IntLiteral,
    MemberAccess, NewObject, Param, Program, Return, StackDecl, StringLiteral,
    UnaryOp, VarDecl, dump,
)
from lexer import Lexer, Token, TokenType

T = TokenType

SIMPLE_TYPES = (T.KW_INT, T.KW_FLOAT, T.KW_STRING)

# Tokens that normally start a new declaration or statement. Used to find a
# safe place to continue after a syntax error.
SYNC_TOKENS = (
    T.KW_INT, T.KW_FLOAT, T.KW_STRING, T.KW_ARRAY, T.KW_STACK, T.KW_VOID,
    T.KW_IF, T.KW_DO, T.KW_FOR, T.KW_WHILE, T.KW_RETURN, T.KW_CLASS,
)


class ParseError(Exception):
    """Raised inside the parser; caught where recovery happens."""


class Parser:
    def __init__(self, tokens: list[Token]):
        # ERROR tokens were already reported by the lexer; drop them here.
        self.tokens = [t for t in tokens if t.type != T.ERROR]
        self.pos = 0
        self.errors: list[str] = []

    # ------------------------------------------------------------- helpers

    def peek(self, offset: int = 0) -> Token:
        index = min(self.pos + offset, len(self.tokens) - 1)   # last is EOF
        return self.tokens[index]

    def at_end(self) -> bool:
        return self.peek().type == T.EOF

    def check(self, *types: TokenType) -> bool:
        return self.peek().type in types

    def advance(self) -> Token:
        tok = self.peek()
        if not self.at_end():
            self.pos += 1
        return tok

    def match(self, *types: TokenType) -> bool:
        """Consume the next token if it has one of the given types."""
        if self.check(*types):
            self.advance()
            return True
        return False

    def previous(self) -> Token:
        return self.tokens[self.pos - 1]

    def expect(self, ttype: TokenType, message: str) -> Token:
        if self.check(ttype):
            return self.advance()
        raise self.error(message)

    def error(self, message: str) -> ParseError:
        tok = self.peek()
        found = "end of file" if tok.type == T.EOF else repr(tok.lexeme)
        self.errors.append(
            f"Syntax error at line {tok.line}, column {tok.column}: "
            f"{message} (found {found})"
        )
        return ParseError(message)

    # ------------------------------------------------------------ recovery

    def synchronize(self) -> None:
        """Skip tokens until a likely statement boundary.

        Braces are tracked so that a whole broken "{ ... }" group is skipped
        together; otherwise its closing brace would be mistaken for the end
        of the enclosing block and cause a cascade of false errors.
        """
        depth = 0
        while not self.at_end():
            if depth == 0 and self.previous().type == T.SEMI:
                return
            if depth == 0 and self.check(T.RBRACE, *SYNC_TOKENS):
                return
            tok = self.advance()
            if tok.type == T.LBRACE:
                depth += 1
            elif tok.type == T.RBRACE:
                depth -= 1
                if depth == 0:
                    return

    def recover(self, start: int) -> None:
        self.synchronize()
        if self.pos == start and not self.at_end():   # guarantee progress
            self.advance()

    # ------------------------------------------------------ program / items

    def parse_program(self) -> Program:
        items = []
        while not self.at_end():
            start = self.pos
            try:
                items.append(self.parse_top_level(allow_class=True))
            except ParseError:
                self.recover(start)
        return Program(items)

    def starts_declaration(self) -> bool:
        """int x / array ... / stack ... / ClassName x"""
        if self.check(*SIMPLE_TYPES, T.KW_ARRAY, T.KW_STACK):
            return True
        return self.check(T.IDENT) and self.peek(1).type == T.IDENT

    def parse_top_level(self, allow_class: bool):
        """Top level of a program, or a member of a class body."""
        if self.check(T.KW_CLASS):
            if not allow_class:
                raise self.error("classes cannot be declared inside a class")
            return self.parse_class()
        if self.check(T.KW_ARRAY, T.KW_STACK):
            return self.parse_declaration()
        if self.check(T.KW_VOID) or self.starts_declaration():
            # type IDENT "(" ... is a function; otherwise a variable
            if self.peek(2).type == T.LPAREN:
                return self.parse_function()
            if self.check(T.KW_VOID):
                raise self.error("'void' can only be used as a function return type")
            return self.parse_declaration()
        raise self.error("expected a declaration, function or class")

    # ---------------------------------------------------------- declarations

    def parse_type(self, allow_void: bool = False) -> str:
        if self.check(*SIMPLE_TYPES, T.IDENT) or (allow_void and self.check(T.KW_VOID)):
            return self.advance().lexeme
        raise self.error("expected a type (int, float, string or a class name)")

    def parse_declaration(self):
        tok = self.peek()
        if self.match(T.KW_ARRAY):
            elem = self.parse_type()
            name = self.expect(T.IDENT, "expected array name").lexeme
            self.expect(T.LBRACKET, "expected '[' after array name")
            size = self.expect(T.INT_LIT, "expected integer array size").lexeme
            self.expect(T.RBRACKET, "expected ']' after array size")
            self.expect(T.SEMI, "expected ';' after array declaration")
            return ArrayDecl(elem, name, int(size), line=tok.line)

        if self.match(T.KW_STACK):
            elem = self.parse_type()
            name = self.expect(T.IDENT, "expected stack name").lexeme
            self.expect(T.SEMI, "expected ';' after stack declaration")
            return StackDecl(elem, name, line=tok.line)

        type_name = self.parse_type()
        name = self.expect(T.IDENT, "expected a variable name").lexeme
        init = None
        if self.match(T.ASSIGN):
            init = self.parse_expression()
        self.expect(T.SEMI, "expected ';' after declaration")
        return VarDecl(type_name, name, init, line=tok.line)

    def parse_function(self) -> FunctionDecl:
        tok = self.peek()
        return_type = self.parse_type(allow_void=True)
        name = self.expect(T.IDENT, "expected function name").lexeme
        self.expect(T.LPAREN, "expected '(' after function name")
        params = []
        if not self.check(T.RPAREN):
            while True:
                ptok = self.peek()
                ptype = self.parse_type()
                pname = self.expect(T.IDENT, "expected parameter name").lexeme
                params.append(Param(ptype, pname, line=ptok.line))
                if not self.match(T.COMMA):
                    break
        self.expect(T.RPAREN, "expected ')' after parameters")
        body = self.parse_block()
        return FunctionDecl(return_type, name, params, body, line=tok.line)

    def parse_class(self) -> ClassDecl:
        tok = self.expect(T.KW_CLASS, "expected 'class'")
        name = self.expect(T.IDENT, "expected class name").lexeme
        parent = None
        if self.match(T.KW_EXTENDS):
            parent = self.expect(T.IDENT, "expected parent class name").lexeme
        self.expect(T.LBRACE, "expected '{' before class body")
        members = []
        while not self.check(T.RBRACE) and not self.at_end():
            start = self.pos
            try:
                members.append(self.parse_top_level(allow_class=False))
            except ParseError:
                self.recover(start)
        self.expect(T.RBRACE, "expected '}' at end of class body")
        return ClassDecl(name, parent, members, line=tok.line)

    # ------------------------------------------------------------ statements

    def parse_block(self) -> Block:
        tok = self.expect(T.LBRACE, "expected '{'")
        statements = []
        while not self.check(T.RBRACE) and not self.at_end():
            start = self.pos
            try:
                statements.append(self.parse_statement())
            except ParseError:
                self.recover(start)
        self.expect(T.RBRACE, "expected '}' to close the block")
        return Block(statements, line=tok.line)

    def parse_statement(self):
        if self.check(T.LBRACE):
            return self.parse_block()
        if self.check(T.KW_IF):
            return self.parse_if()
        if self.check(T.KW_DO):
            return self.parse_do_while()
        if self.check(T.KW_FOR):
            return self.parse_for()
        if self.check(T.KW_RETURN):
            return self.parse_return()
        if self.starts_declaration():
            return self.parse_declaration()
        return self.parse_expression_statement()

    def parse_if(self) -> If:
        tok = self.advance()                                   # 'if'
        self.expect(T.LPAREN, "expected '(' after 'if'")
        cond = self.parse_expression()
        self.expect(T.RPAREN, "expected ')' after condition")
        then_branch = self.parse_statement()
        else_branch = None
        if self.match(T.KW_ELSE):          # binds to the nearest 'if'
            else_branch = self.parse_statement()
        return If(cond, then_branch, else_branch, line=tok.line)

    def parse_do_while(self) -> DoWhile:
        tok = self.advance()                                   # 'do'
        body = self.parse_statement()
        self.expect(T.KW_WHILE, "expected 'while' after the body of 'do'")
        self.expect(T.LPAREN, "expected '(' after 'while'")
        cond = self.parse_expression()
        self.expect(T.RPAREN, "expected ')' after condition")
        self.expect(T.SEMI, "expected ';' after do-while")
        return DoWhile(body, cond, line=tok.line)

    def parse_for(self) -> For:
        tok = self.advance()                                   # 'for'
        self.expect(T.LPAREN, "expected '(' after 'for'")

        if self.match(T.SEMI):
            init = None
        elif self.starts_declaration():
            init = self.parse_declaration()                    # consumes ';'
        else:
            init = self.parse_expression_statement()           # consumes ';'

        cond = None if self.check(T.SEMI) else self.parse_expression()
        self.expect(T.SEMI, "expected ';' after loop condition")

        update = None if self.check(T.RPAREN) else self.parse_expression()
        self.expect(T.RPAREN, "expected ')' after for clauses")

        body = self.parse_statement()
        return For(init, cond, update, body, line=tok.line)

    def parse_return(self) -> Return:
        tok = self.advance()                                   # 'return'
        value = None if self.check(T.SEMI) else self.parse_expression()
        self.expect(T.SEMI, "expected ';' after return")
        return Return(value, line=tok.line)

    def parse_expression_statement(self) -> ExprStmt:
        tok = self.peek()
        expr = self.parse_expression()
        self.expect(T.SEMI, "expected ';' after expression")
        return ExprStmt(expr, line=tok.line)

    # ----------------------------------------------------------- expressions
    # One method per precedence level, loosest first (see grammar.md 4.2).

    def parse_expression(self):
        return self.parse_assignment()

    def parse_assignment(self):
        left = self.parse_equality()
        if self.check(T.ASSIGN):
            eq = self.advance()
            if not isinstance(left, (Identifier, Index, MemberAccess)):
                self.errors.append(
                    f"Syntax error at line {eq.line}, column {eq.column}: "
                    f"invalid assignment target"
                )
                raise ParseError("invalid assignment target")
            value = self.parse_assignment()          # right-associative
            return Assign(left, value, line=eq.line)
        return left

    def parse_equality(self):
        left = self.parse_comparison()
        while self.check(T.EQ):
            op = self.advance()
            right = self.parse_comparison()
            left = BinaryOp(op.lexeme, left, right, line=op.line)
        return left

    def parse_comparison(self):
        left = self.parse_addition()
        while self.check(T.GT, T.LT):
            op = self.advance()
            right = self.parse_addition()
            left = BinaryOp(op.lexeme, left, right, line=op.line)
        return left

    def parse_addition(self):
        left = self.parse_multiplication()
        while self.check(T.PLUS, T.MINUS):
            op = self.advance()
            right = self.parse_multiplication()
            left = BinaryOp(op.lexeme, left, right, line=op.line)
        return left

    def parse_multiplication(self):
        left = self.parse_unary()
        while self.check(T.STAR, T.SLASH):
            op = self.advance()
            right = self.parse_unary()
            left = BinaryOp(op.lexeme, left, right, line=op.line)
        return left

    def parse_unary(self):
        if self.check(T.MINUS):
            op = self.advance()
            return UnaryOp("-", self.parse_unary(), line=op.line)
        return self.parse_postfix()

    def parse_postfix(self):
        expr = self.parse_primary()
        while True:
            if self.check(T.LPAREN):
                tok = self.advance()
                expr = Call(expr, self.parse_arguments(), line=tok.line)
            elif self.check(T.LBRACKET):
                tok = self.advance()
                index = self.parse_expression()
                self.expect(T.RBRACKET, "expected ']' after index")
                expr = Index(expr, index, line=tok.line)
            elif self.check(T.DOT):
                tok = self.advance()
                name = self.expect(T.IDENT, "expected a member name after '.'").lexeme
                expr = MemberAccess(expr, name, line=tok.line)
            else:
                return expr

    def parse_arguments(self) -> list:
        """After '(' has been consumed: arguments and the closing ')'."""
        args = []
        if not self.check(T.RPAREN):
            while True:
                args.append(self.parse_expression())
                if not self.match(T.COMMA):
                    break
        self.expect(T.RPAREN, "expected ')' after arguments")
        return args

    def parse_primary(self):
        tok = self.peek()
        if self.match(T.INT_LIT):
            return IntLiteral(int(tok.lexeme), line=tok.line)
        if self.match(T.FLOAT_LIT):
            return FloatLiteral(float(tok.lexeme), line=tok.line)
        if self.match(T.STRING_LIT):
            return StringLiteral(tok.lexeme[1:-1], line=tok.line)
        if self.match(T.IDENT):
            return Identifier(tok.lexeme, line=tok.line)
        if self.match(T.LPAREN):
            expr = self.parse_expression()
            self.expect(T.RPAREN, "expected ')' after expression")
            return expr
        if self.match(T.KW_NEW):
            name = self.expect(T.IDENT, "expected class name after 'new'").lexeme
            self.expect(T.LPAREN, "expected '(' after class name")
            return NewObject(name, self.parse_arguments(), line=tok.line)
        raise self.error("expected an expression")


def parse(source: str):
    """Lex and parse source text. Returns (program, errors)."""
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    program = parser.parse_program()
    return program, lexer.errors + parser.errors


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as f:
            text = f.read()
    else:
        text = "int x = 1 + 2 * 3;\nif (x > 3) x = x - 1; else x = 0;\n"

    program, errors = parse(text)
    print(dump(program))
    if errors:
        print("ERRORS:")
        for e in errors:
            print(" ", e)
    else:
        print("Parsed with no errors.")