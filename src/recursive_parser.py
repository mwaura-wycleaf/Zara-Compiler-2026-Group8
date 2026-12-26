
# Owner: Member 2
# Week 3: Recursive descent parser

from src.ast_nodes import (
    Program,
    VariableDeclaration,
    Parameter,
    FunctionDeclaration,
    Block,
    Assignment,
    IfStatement,
    ForStatement,
    DoWhileStatement,
    ReturnStatement,
    ExpressionStatement,
    BinaryExpression,
    UnaryExpression,
    Literal,
    Identifier,
    ArrayLiteral,
    FunctionCall,
)


class ParserError(Exception):
    """Raised when Zara source code contains invalid syntax."""
    pass


class Parser:
    TYPES = {
        "INTEGER": "Integer",
        "FLOAT": "Float",
        "STRING": "String",
        "BOOLEAN": "Boolean",
        "ARRAY": "Array",
        "STACK": "Stack",
    }

    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0

    def peek(self):
        return self.tokens[self.current]

    def previous(self):
        return self.tokens[self.current - 1]

    def check(self, token_type):
        return self.peek().type == token_type

    def advance(self):
        if not self.check("EOF"):
            self.current += 1
        return self.previous()

    def match(self, *token_types):
        if self.peek().type in token_types:
            self.advance()
            return True
        return False

    def consume(self, token_type, message):
        if self.check(token_type):
            return self.advance()

        token = self.peek()
        raise ParserError(
            f"{message} at line {token.line}, "
            f"column {token.column}. "
            f"Found {token.type} ({token.value!r})."
        )

    def parse(self):
        declarations = []

        while not self.check("EOF"):
            declarations.append(self.parse_declaration())

        return Program(declarations)

    # --------------------------------
    # Declarations
    # --------------------------------

    def parse_declaration(self):
        if self.check("FUNCTION"):
            return self.parse_function()

        if self.peek().type in self.TYPES:
            return self.parse_variable_declaration()

        return self.parse_statement()

    def parse_variable_declaration(self, semicolon=True):
        data_type = self.TYPES[self.advance().type]

        name = self.consume(
            "IDENTIFIER",
            "Expected a variable name"
        ).value

        initializer = None

        if self.match("ASSIGN"):
            initializer = self.parse_expression()

        if semicolon:
            self.consume("SEMICOLON", "Expected ';' after declaration")

        return VariableDeclaration(
            data_type,
            name,
            initializer
        )

    def parse_function(self):
        self.consume("FUNCTION", "Expected 'function'")

        name = self.consume(
            "IDENTIFIER",
            "Expected a function name"
        ).value

        self.consume("LEFT_PAREN", "Expected '(' after function name")

        parameters = []

        if not self.check("RIGHT_PAREN"):
            parameters.append(self.parse_parameter())

            while self.match("COMMA"):
                parameters.append(self.parse_parameter())

        self.consume("RIGHT_PAREN", "Expected ')' after parameters")

        body = self.parse_block()

        return FunctionDeclaration(name, parameters, body)

    def parse_parameter(self):
        if self.peek().type not in self.TYPES:
            token = self.peek()
            raise ParserError(
                f"Expected parameter type at line {token.line}, "
                f"column {token.column}"
            )

        data_type = self.TYPES[self.advance().type]

        name = self.consume(
            "IDENTIFIER",
            "Expected parameter name"
        ).value

        return Parameter(data_type, name)

    # --------------------------------
    # Statements
    # --------------------------------

    def parse_statement(self):
        if self.check("LEFT_BRACE"):
            return self.parse_block()

        if self.match("IF"):
            return self.parse_if()

        if self.match("FOR"):
            return self.parse_for()

        if self.match("DO"):
            return self.parse_do_while()

        if self.match("RETURN"):
            return self.parse_return()

        if self.peek().type in self.TYPES:
            return self.parse_variable_declaration()

        if self.check("IDENTIFIER") and self.current + 1 < len(self.tokens):
            if self.tokens[self.current + 1].type == "ASSIGN":
                return self.parse_assignment()

        return self.parse_expression_statement()

    def parse_block(self):
        self.consume("LEFT_BRACE", "Expected '{'")

        statements = []

        while not self.check("RIGHT_BRACE") and not self.check("EOF"):
            statements.append(self.parse_declaration())

        self.consume("RIGHT_BRACE", "Expected '}' after block")

        return Block(statements)

    def parse_assignment(self, semicolon=True):
        name = self.consume(
            "IDENTIFIER",
            "Expected variable name"
        ).value

        self.consume("ASSIGN", "Expected '=' in assignment")

        value = self.parse_expression()

        if semicolon:
            self.consume("SEMICOLON", "Expected ';' after assignment")

        return Assignment(name, value)

    def parse_if(self):
        self.consume("LEFT_PAREN", "Expected '(' after if")

        condition = self.parse_expression()

        self.consume("RIGHT_PAREN", "Expected ')' after condition")

        then_branch = self.parse_block()
        else_branch = None

        if self.match("ELSE"):
            else_branch = self.parse_block()

        return IfStatement(condition, then_branch, else_branch)

    def parse_for(self):
        self.consume("LEFT_PAREN", "Expected '(' after for")

        initializer = None

        if not self.check("SEMICOLON"):
            if self.peek().type in self.TYPES:
                initializer = self.parse_variable_declaration(
                    semicolon=False
                )
            else:
                initializer = self.parse_assignment(semicolon=False)

        self.consume(
            "SEMICOLON",
            "Expected ';' after for initializer"
        )

        condition = None

        if not self.check("SEMICOLON"):
            condition = self.parse_expression()

        self.consume(
            "SEMICOLON",
            "Expected ';' after for condition"
        )

        update = None

        if not self.check("RIGHT_PAREN"):
            if self.check("IDENTIFIER") and self.current + 1 < len(self.tokens):
                if self.tokens[self.current + 1].type == "ASSIGN":
                    update = self.parse_assignment(semicolon=False)
                else:
                    update = self.parse_expression()
            else:
                update = self.parse_expression()

        self.consume("RIGHT_PAREN", "Expected ')' after for clauses")

        body = self.parse_block()

        return ForStatement(initializer, condition, update, body)

    def parse_do_while(self):
        body = self.parse_block()

        self.consume("WHILE", "Expected 'while' after do block")
        self.consume("LEFT_PAREN", "Expected '(' after while")

        condition = self.parse_expression()

        self.consume("RIGHT_PAREN", "Expected ')' after condition")
        self.consume("SEMICOLON", "Expected ';' after do-while")

        return DoWhileStatement(body, condition)

    def parse_return(self):
        value = None

        if not self.check("SEMICOLON"):
            value = self.parse_expression()

        self.consume("SEMICOLON", "Expected ';' after return")

        return ReturnStatement(value)

    def parse_expression_statement(self):
        expression = self.parse_expression()

        self.consume("SEMICOLON", "Expected ';' after expression")

        return ExpressionStatement(expression)

    # --------------------------------
    # Expressions and precedence
    # --------------------------------

    def parse_expression(self):
        return self.parse_logical_or()

    def parse_logical_or(self):
        expression = self.parse_logical_and()

        while self.match("OR"):
            operator = self.previous().value
            right = self.parse_logical_and()
            expression = BinaryExpression(expression, operator, right)

        return expression

    def parse_logical_and(self):
        expression = self.parse_equality()

        while self.match("AND"):
            operator = self.previous().value
            right = self.parse_equality()
            expression = BinaryExpression(expression, operator, right)

        return expression

    def parse_equality(self):
        expression = self.parse_comparison()

        while self.match("EQUAL", "NOT_EQUAL"):
            operator = self.previous().value
            right = self.parse_comparison()
            expression = BinaryExpression(expression, operator, right)

        return expression

    def parse_comparison(self):
        expression = self.parse_term()

        while self.match(
            "LESS",
            "GREATER",
            "LESS_EQUAL",
            "GREATER_EQUAL"
        ):
            operator = self.previous().value
            right = self.parse_term()
            expression = BinaryExpression(expression, operator, right)

        return expression

    def parse_term(self):
        expression = self.parse_factor()

        while self.match("PLUS", "MINUS"):
            operator = self.previous().value
            right = self.parse_factor()
            expression = BinaryExpression(expression, operator, right)

        return expression

    def parse_factor(self):
        expression = self.parse_unary()

        while self.match("MULTIPLY", "DIVIDE", "MODULO"):
            operator = self.previous().value
            right = self.parse_unary()
            expression = BinaryExpression(expression, operator, right)

        return expression

    def parse_unary(self):
        if self.match("NOT", "MINUS"):
            operator = self.previous().value
            operand = self.parse_unary()
            return UnaryExpression(operator, operand)

        return self.parse_primary()

    def parse_primary(self):
        if self.match("INTEGER_LITERAL"):
            return Literal(int(self.previous().value))

        if self.match("FLOAT_LITERAL"):
            return Literal(float(self.previous().value))

        if self.match("STRING_LITERAL"):
            value = self.previous().value
            return Literal(value[1:-1])

        if self.match("TRUE"):
            return Literal(True)

        if self.match("FALSE"):
            return Literal(False)

        if self.match("LEFT_PAREN"):
            expression = self.parse_expression()
            self.consume("RIGHT_PAREN", "Expected ')' after expression")
            return expression

        if self.match("LEFT_BRACKET"):
            elements = []

            if not self.check("RIGHT_BRACKET"):
                elements.append(self.parse_expression())

                while self.match("COMMA"):
                    elements.append(self.parse_expression())

            self.consume("RIGHT_BRACKET", "Expected ']' after array")

            return ArrayLiteral(elements)

        if self.match("IDENTIFIER"):
            name = self.previous().value

            if self.match("LEFT_PAREN"):
                arguments = []

                if not self.check("RIGHT_PAREN"):
                    arguments.append(self.parse_expression())

                    while self.match("COMMA"):
                        arguments.append(self.parse_expression())

                self.consume(
                    "RIGHT_PAREN",
                    "Expected ')' after function arguments"
                )

                return FunctionCall(name, arguments)

            return Identifier(name)

        token = self.peek()

        raise ParserError(
            f"Expected an expression at line {token.line}, "
            f"column {token.column}. "
            f"Found {token.type} ({token.value!r})."
        )


def parse(source_code):
    from src.lexer import tokenize

    tokens = tokenize(source_code)
    return Parser(tokens).parse()
