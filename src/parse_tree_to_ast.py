import ast as python_ast

from .ast_nodes import (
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


class ParseTreeConversionError(Exception):
    """Raised when an SLR parse tree cannot be converted into the shared AST."""


TYPE_NAMES = {
    "INTEGER": "Integer",
    "FLOAT": "Float",
    "STRING": "String",
    "BOOLEAN": "Boolean",
    "ARRAY": "Array",
    "STACK": "Stack",
}

OPERATORS = {
    "OR": "||",
    "AND": "&&",
    "EQUAL": "==",
    "NOT_EQUAL": "!=",
    "LESS": "<",
    "GREATER": ">",
    "LESS_EQUAL": "<=",
    "GREATER_EQUAL": ">=",
    "PLUS": "+",
    "MINUS": "-",
    "MULTIPLY": "*",
    "DIVIDE": "/",
    "MODULO": "%",
    "NOT": "!",
}


def _require_node(node, expected=None):
    if not hasattr(node, "symbol") or not hasattr(node, "children"):
        raise ParseTreeConversionError(
            f"Expected a ParseNode, received {type(node).__name__}."
        )

    if expected is not None and node.symbol != expected:
        raise ParseTreeConversionError(
            f"Expected {expected}, received {node.symbol}."
        )

    return node


def _terminal_value(node):
    _require_node(node)

    if node.children:
        raise ParseTreeConversionError(
            f"Expected terminal {node.symbol}, but it has children."
        )

    return node.value


def _flatten(node, list_symbol, item_symbol=None):
    """Flatten left-recursive grammar lists while preserving source order."""
    _require_node(node, list_symbol)

    # Empty production: List -> epsilon
    if not node.children:
        return []

    # Base production: List -> Item
    if len(node.children) == 1:
        return [_convert(node.children[0])]

    # Recursive production without a separator:
    # DeclarationList -> DeclarationList Declaration
    # BlockItems -> BlockItems Declaration
    if len(node.children) == 2:
        left, right = node.children

        if left.symbol != list_symbol:
            raise ParseTreeConversionError(
                f"Invalid recursive list structure for {list_symbol}."
            )

        return _flatten(left, list_symbol) + [_convert(right)]

    # Recursive comma-separated production:
    # Parameters -> Parameters COMMA Parameter
    # Arguments -> Arguments COMMA Expression
    # ArrayElements -> ArrayElements COMMA Expression
    if len(node.children) == 3:
        left, separator, right = node.children

        if left.symbol != list_symbol or separator.symbol != "COMMA":
            raise ParseTreeConversionError(
                f"Invalid comma-separated list structure for {list_symbol}."
            )

        return _flatten(left, list_symbol) + [_convert(right)]

    raise ParseTreeConversionError(
        f"Unexpected number of children in {list_symbol}: {len(node.children)}."
    )


def _convert_type(node):
    _require_node(node, "Type")

    if len(node.children) != 1:
        raise ParseTreeConversionError("Invalid Type production.")

    token = node.children[0]

    if token.symbol not in TYPE_NAMES:
        raise ParseTreeConversionError(
            f"Unsupported data type token: {token.symbol}."
        )

    return TYPE_NAMES[token.symbol]


def _convert_expression(node):
    _require_node(node)

    symbol = node.symbol

    # Expression and precedence wrappers.
    if symbol in {
        "Expression",
        "LogicalOr",
        "LogicalAnd",
        "Equality",
        "Comparison",
        "Term",
        "Factor",
    }:
        if len(node.children) == 1:
            return _convert_expression(node.children[0])

        if len(node.children) == 3:
            left, operator, right = node.children

            if operator.symbol not in OPERATORS:
                raise ParseTreeConversionError(
                    f"Unknown binary operator: {operator.symbol}."
                )

            return BinaryExpression(
                left=_convert_expression(left),
                operator=OPERATORS[operator.symbol],
                right=_convert_expression(right),
            )

        raise ParseTreeConversionError(
            f"Invalid expression production: {symbol}."
        )

    if symbol == "Unary":
        if len(node.children) == 1:
            return _convert_expression(node.children[0])

        if len(node.children) == 2:
            operator, operand = node.children

            if operator.symbol not in {"NOT", "MINUS"}:
                raise ParseTreeConversionError(
                    f"Unknown unary operator: {operator.symbol}."
                )

            return UnaryExpression(
                operator=OPERATORS[operator.symbol],
                operand=_convert_expression(operand),
            )

        raise ParseTreeConversionError("Invalid Unary production.")

    if symbol == "Primary":
        if len(node.children) == 3:
            if node.children[0].symbol != "LEFT_PAREN":
                raise ParseTreeConversionError(
                    "Invalid parenthesized Primary production."
                )
            return _convert_expression(node.children[1])

        if len(node.children) == 1:
            return _convert_expression(node.children[0])

        raise ParseTreeConversionError("Invalid Primary production.")

    if symbol == "IDENTIFIER":
        return Identifier(str(_terminal_value(node)))

    if symbol == "FunctionCall":
        return _convert_function_call(node)

    if symbol == "ArrayLiteral":
        return _convert_array_literal(node)

    if symbol == "INTEGER_LITERAL":
        return Literal(int(_terminal_value(node)))

    if symbol == "FLOAT_LITERAL":
        return Literal(float(_terminal_value(node)))

    if symbol == "STRING_LITERAL":
        try:
            value = python_ast.literal_eval(_terminal_value(node))
        except (ValueError, SyntaxError) as error:
            raise ParseTreeConversionError(
                "Invalid string literal in parse tree."
            ) from error

        return Literal(value)

    if symbol == "TRUE":
        return Literal(True)

    if symbol == "FALSE":
        return Literal(False)

    raise ParseTreeConversionError(
        f"Unsupported expression node: {symbol}."
    )


def _convert_declaration(node):
    _require_node(node, "Declaration")

    if len(node.children) != 1:
        raise ParseTreeConversionError("Invalid Declaration production.")

    return _convert(node.children[0])


def _convert_variable_declaration(node):
    _require_node(node, "VariableDeclaration")

    if len(node.children) == 3:
        data_type, identifier, _semicolon = node.children

        return VariableDeclaration(
            data_type=_convert_type(data_type),
            name=str(_terminal_value(identifier)),
            initializer=None,
        )

    if len(node.children) == 5:
        data_type, identifier, _assign, expression, _semicolon = node.children

        return VariableDeclaration(
            data_type=_convert_type(data_type),
            name=str(_terminal_value(identifier)),
            initializer=_convert_expression(expression),
        )

    raise ParseTreeConversionError(
        "Invalid VariableDeclaration production."
    )


def _convert_parameters_opt(node):
    _require_node(node, "ParametersOpt")

    if not node.children:
        return []

    return _flatten(node.children[0], "Parameters")


def _convert_function(node):
    _require_node(node, "FunctionDeclaration")

    if len(node.children) != 6:
        raise ParseTreeConversionError(
            "Invalid FunctionDeclaration production."
        )

    _function, name, _left_paren, parameters, _right_paren, body = (
        node.children
    )

    return FunctionDeclaration(
        name=str(_terminal_value(name)),
        parameters=_convert_parameters_opt(parameters),
        body=_convert_block(body),
    )


def _convert_parameter(node):
    _require_node(node, "Parameter")

    if len(node.children) != 2:
        raise ParseTreeConversionError("Invalid Parameter production.")

    data_type, name = node.children

    return Parameter(
        data_type=_convert_type(data_type),
        name=str(_terminal_value(name)),
    )


def _convert_block(node):
    _require_node(node, "Block")

    if len(node.children) != 3:
        raise ParseTreeConversionError("Invalid Block production.")

    _left_brace, items_opt, _right_brace = node.children

    statements = []

    if items_opt.children:
        items = items_opt.children[0]

        if items.symbol == "BlockItems":
            statements = _flatten(items, "BlockItems")
        else:
            statements = [_convert(items)]

    return Block(statements=statements)


def _convert_assignment(node):
    _require_node(node, "Assignment")

    if len(node.children) != 4:
        raise ParseTreeConversionError("Invalid Assignment production.")

    identifier, _assign, expression, _semicolon = node.children

    return Assignment(
        name=str(_terminal_value(identifier)),
        value=_convert_expression(expression),
    )


def _convert_if(node):
    _require_node(node, "IfStatement")

    if len(node.children) != 6:
        raise ParseTreeConversionError("Invalid IfStatement production.")

    _if, _left_paren, condition, _right_paren, then_block, else_opt = (
        node.children
    )

    else_block = None

    if else_opt.children:
        if len(else_opt.children) != 2:
            raise ParseTreeConversionError("Invalid ElseOpt production.")

        _else, else_block_node = else_opt.children
        else_block = _convert_block(else_block_node)

    return IfStatement(
        condition=_convert_expression(condition),
        then_branch=_convert_block(then_block),
        else_branch=else_block,
    )


def _convert_for_initializer(node):
    _require_node(node, "ForInitializer")

    if len(node.children) == 2:
        data_type, identifier = node.children

        return VariableDeclaration(
            data_type=_convert_type(data_type),
            name=str(_terminal_value(identifier)),
            initializer=None,
        )

    if len(node.children) == 4:
        data_type, identifier, _assign, expression = node.children

        return VariableDeclaration(
            data_type=_convert_type(data_type),
            name=str(_terminal_value(identifier)),
            initializer=_convert_expression(expression),
        )

    if len(node.children) == 3:
        identifier, _assign, expression = node.children

        return Assignment(
            name=str(_terminal_value(identifier)),
            value=_convert_expression(expression),
        )

    raise ParseTreeConversionError(
        "Invalid ForInitializer production."
    )


def _convert_optional_expression(node, expected_symbol):
    _require_node(node, expected_symbol)

    if not node.children:
        return None

    return _convert_expression(node.children[0])


def _convert_for_update(node):
    _require_node(node, "ForUpdateOpt")

    if not node.children:
        return None

    update = node.children[0]

    if update.symbol != "ForUpdate":
        raise ParseTreeConversionError("Invalid ForUpdateOpt production.")

    if len(update.children) != 3:
        raise ParseTreeConversionError("Invalid ForUpdate production.")

    identifier, _assign, expression = update.children

    return Assignment(
        name=str(_terminal_value(identifier)),
        value=_convert_expression(expression),
    )


def _convert_for(node):
    _require_node(node, "ForStatement")

    if len(node.children) != 9:
        raise ParseTreeConversionError("Invalid ForStatement production.")

    (
        _for,
        _left_paren,
        initializer_opt,
        _first_semicolon,
        condition_opt,
        _second_semicolon,
        update_opt,
        _right_paren,
        body,
    ) = node.children

    initializer = None

    if initializer_opt.children:
        initializer = _convert_for_initializer(
            initializer_opt.children[0]
        )

    condition = _convert_optional_expression(
        condition_opt,
        "ExpressionOpt",
    )

    update = _convert_for_update(update_opt)

    return ForStatement(
        initializer=initializer,
        condition=condition,
        update=update,
        body=_convert_block(body),
    )


def _convert_do_while(node):
    _require_node(node, "DoWhileStatement")

    if len(node.children) != 7:
        raise ParseTreeConversionError(
            "Invalid DoWhileStatement production."
        )

    _do, body, _while, _left_paren, condition, _right_paren, _semicolon = (
        node.children
    )

    return DoWhileStatement(
        body=_convert_block(body),
        condition=_convert_expression(condition),
    )


def _convert_return(node):
    _require_node(node, "ReturnStatement")

    if len(node.children) != 3:
        raise ParseTreeConversionError("Invalid ReturnStatement production.")

    _return, expression_opt, _semicolon = node.children

    return ReturnStatement(
        value=_convert_optional_expression(
            expression_opt,
            "ExpressionOpt",
        )
    )


def _convert_expression_statement(node):
    _require_node(node, "ExpressionStatement")

    if len(node.children) != 2:
        raise ParseTreeConversionError(
            "Invalid ExpressionStatement production."
        )

    expression, _semicolon = node.children

    return ExpressionStatement(
        expression=_convert_expression(expression)
    )


def _convert_function_call(node):
    _require_node(node, "FunctionCall")

    if len(node.children) != 4:
        raise ParseTreeConversionError("Invalid FunctionCall production.")

    name, _left_paren, arguments_opt, _right_paren = node.children

    arguments = []

    if arguments_opt.children:
        arguments_node = arguments_opt.children[0]

        if arguments_node.symbol == "Arguments":
            arguments = _flatten(arguments_node, "Arguments")
        else:
            arguments = [_convert_expression(arguments_node)]

    return FunctionCall(
        name=str(_terminal_value(name)),
        arguments=arguments,
    )


def _convert_array_literal(node):
    _require_node(node, "ArrayLiteral")

    if len(node.children) != 3:
        raise ParseTreeConversionError("Invalid ArrayLiteral production.")

    _left_bracket, elements_opt, _right_bracket = node.children

    elements = []

    if elements_opt.children:
        elements_node = elements_opt.children[0]

        if elements_node.symbol == "ArrayElements":
            elements = _flatten(elements_node, "ArrayElements")
        else:
            elements = [_convert_expression(elements_node)]

    return ArrayLiteral(elements=elements)


def _convert_statement(node):
    _require_node(node, "Statement")

    if len(node.children) != 1:
        raise ParseTreeConversionError("Invalid Statement production.")

    return _convert(node.children[0])


def _convert(node):
    _require_node(node)

    symbol = node.symbol

    if symbol == "Program":
        if len(node.children) != 1:
            raise ParseTreeConversionError("Invalid Program production.")

        declarations = _flatten(
            node.children[0],
            "DeclarationList",
        )

        return Program(declarations=declarations)

    if symbol == "DeclarationList":
        return _flatten(node, "DeclarationList")

    if symbol == "Declaration":
        return _convert_declaration(node)

    if symbol == "VariableDeclaration":
        return _convert_variable_declaration(node)

    if symbol == "FunctionDeclaration":
        return _convert_function(node)

    if symbol == "Statement":
        return _convert_statement(node)

    if symbol == "Assignment":
        return _convert_assignment(node)

    if symbol == "IfStatement":
        return _convert_if(node)

    if symbol == "ForStatement":
        return _convert_for(node)

    if symbol == "DoWhileStatement":
        return _convert_do_while(node)

    if symbol == "ReturnStatement":
        return _convert_return(node)

    if symbol == "ExpressionStatement":
        return _convert_expression_statement(node)

    if symbol == "Block":
        return _convert_block(node)

    if symbol == "Parameter":
        return _convert_parameter(node)

    if symbol == "Expression":
        return _convert_expression(node)

    raise ParseTreeConversionError(
        f"Unsupported parse-tree node: {symbol}."
    )


def convert_parse_tree(root):
    """
    Convert the SLR parser's Program ParseNode into the shared Program AST.

    The returned AST can be passed to semantic analysis, SDT and TAC generation.
    """
    _require_node(root, "Program")
    result = _convert(root)

    if not isinstance(result, Program):
        raise ParseTreeConversionError(
            "Conversion did not produce a Program AST."
        )

    return result
