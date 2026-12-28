
# Owner: Member 3
# Week 5: Semantic analysis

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

from src.symbol_table import SymbolTable


class SemanticError(Exception):
    """Raised when Zara source code contains semantic errors."""
    pass


class SemanticAnalyzer:
    TYPES = {
        "Integer",
        "Float",
        "String",
        "Boolean",
        "Array",
        "Stack",
    }

    def __init__(self):
        self.symbol_table = SymbolTable()
        self.functions = {}
        self.current_function = None
        self.return_types = []

    def analyze(self, program):
        """Analyze a complete Zara AST."""
        if not isinstance(program, Program):
            raise SemanticError("Expected a Program AST node")

        self.functions = {}
        self.symbol_table = SymbolTable()

        # Register function signatures before checking statements.
        for declaration in program.declarations:
            if isinstance(declaration, FunctionDeclaration):
                self._register_function(declaration)

        for declaration in program.declarations:
            self._visit(declaration)

        return True

    def _register_function(self, function):
        if function.name in self.functions:
            raise SemanticError(
                f"Function '{function.name}' is already declared"
            )

        parameter_names = set()

        for parameter in function.parameters:
            self._check_type(parameter.data_type)

            if parameter.name in parameter_names:
                raise SemanticError(
                    f"Duplicate parameter '{parameter.name}' "
                    f"in function '{function.name}'"
                )

            parameter_names.add(parameter.name)

        self.functions[function.name] = {
            "parameters": function.parameters,
            "return_types": [],
        }

    def _check_type(self, data_type):
        if data_type not in self.TYPES:
            raise SemanticError(
                f"Unsupported data type '{data_type}'"
            )

    def _compatible(self, expected, actual):
        """Check whether an actual type can be used as an expected type."""
        if expected == actual:
            return True

        # Allow safe integer-to-float widening.
        if expected == "Float" and actual == "Integer":
            return True

        return False

    def _require_compatible(self, expected, actual, context):
        if actual == "Unknown":
            return

        if not self._compatible(expected, actual):
            raise SemanticError(
                f"Type mismatch in {context}: "
                f"expected {expected}, got {actual}"
            )

    def _visit(self, node):
        if isinstance(node, Program):
            for declaration in node.declarations:
                self._visit(declaration)

        elif isinstance(node, VariableDeclaration):
            self._visit_variable_declaration(node)

        elif isinstance(node, FunctionDeclaration):
            self._visit_function(node)

        elif isinstance(node, Block):
            self._visit_block(node)

        elif isinstance(node, Assignment):
            self._visit_assignment(node)

        elif isinstance(node, IfStatement):
            self._visit_if(node)

        elif isinstance(node, ForStatement):
            self._visit_for(node)

        elif isinstance(node, DoWhileStatement):
            self._visit_do_while(node)

        elif isinstance(node, ReturnStatement):
            self._visit_return(node)

        elif isinstance(node, ExpressionStatement):
            self._infer_expression(node.expression)

        else:
            raise SemanticError(
                f"Unsupported AST node: {type(node).__name__}"
            )

    def _visit_variable_declaration(self, node):
        self._check_type(node.data_type)

        # Evaluate the initializer before introducing the new variable.
        value_type = None

        if node.initializer is not None:
            value_type = self._infer_expression(node.initializer)

            self._require_compatible(
                node.data_type,
                value_type,
                f"initialization of '{node.name}'"
            )

        try:
            self.symbol_table.declare(
                node.name,
                node.data_type
            )
        except ValueError as error:
            raise SemanticError(str(error)) from error

    def _visit_function(self, node):
        previous_function = self.current_function
        previous_returns = self.return_types

        self.current_function = node.name
        self.return_types = []

        self.symbol_table.enter_scope()

        try:
            for parameter in node.parameters:
                self.symbol_table.declare(
                    parameter.name,
                    parameter.data_type
                )

            self._visit(node.body)

            self.functions[node.name]["return_types"] = (
                self.return_types.copy()
            )

        finally:
            self.symbol_table.exit_scope()
            self.current_function = previous_function
            self.return_types = previous_returns

    def _visit_block(self, node):
        self.symbol_table.enter_scope()

        try:
            for statement in node.statements:
                self._visit(statement)
        finally:
            self.symbol_table.exit_scope()

    def _visit_assignment(self, node):
        symbol = self.symbol_table.lookup(node.name)

        if symbol is None:
            raise SemanticError(
                f"Variable '{node.name}' is not declared"
            )

        value_type = self._infer_expression(node.value)

        self._require_compatible(
            symbol["type"],
            value_type,
            f"assignment to '{node.name}'"
        )

        self.symbol_table.update(node.name, None)

    def _visit_if(self, node):
        condition_type = self._infer_expression(node.condition)

        self._require_compatible(
            "Boolean",
            condition_type,
            "if condition"
        )

        self._visit(node.then_branch)

        if node.else_branch is not None:
            self._visit(node.else_branch)

    def _visit_for(self, node):
        self.symbol_table.enter_scope()

        try:
            if node.initializer is not None:
                self._visit(node.initializer)

            if node.condition is not None:
                condition_type = self._infer_expression(
                    node.condition
                )
                self._require_compatible(
                    "Boolean",
                    condition_type,
                    "for condition"
                )

            if node.update is not None:
                if isinstance(node.update, Assignment):
                    self._visit_assignment(node.update)
                else:
                    self._infer_expression(node.update)

            self._visit(node.body)

        finally:
            self.symbol_table.exit_scope()

    def _visit_do_while(self, node):
        self._visit(node.body)

        condition_type = self._infer_expression(node.condition)

        self._require_compatible(
            "Boolean",
            condition_type,
            "do-while condition"
        )

    def _visit_return(self, node):
        if self.current_function is None:
            raise SemanticError(
                "'return' statement must be inside a function"
            )

        if node.value is None:
            self.return_types.append("Void")
        else:
            self.return_types.append(
                self._infer_expression(node.value)
            )

    def _infer_expression(self, node):
        if isinstance(node, Literal):
            if isinstance(node.value, bool):
                return "Boolean"

            if isinstance(node.value, int):
                return "Integer"

            if isinstance(node.value, float):
                return "Float"

            if isinstance(node.value, str):
                return "String"

            raise SemanticError(
                f"Unsupported literal: {node.value!r}"
            )

        if isinstance(node, Identifier):
            symbol = self.symbol_table.lookup(node.name)

            if symbol is None:
                raise SemanticError(
                    f"Variable '{node.name}' is not declared"
                )

            return symbol["type"]

        if isinstance(node, ArrayLiteral):
            for element in node.elements:
                self._infer_expression(element)

            return "Array"

        if isinstance(node, UnaryExpression):
            operand_type = self._infer_expression(node.operand)

            if node.operator == "-":
                if operand_type not in ("Integer", "Float", "Unknown"):
                    raise SemanticError(
                        "Unary '-' requires a numeric operand"
                    )
                return operand_type

            if node.operator == "!":
                self._require_compatible(
                    "Boolean",
                    operand_type,
                    "logical NOT"
                )
                return "Boolean"

        if isinstance(node, BinaryExpression):
            return self._infer_binary_expression(node)

        if isinstance(node, FunctionCall):
            return self._infer_function_call(node)

        raise SemanticError(
            f"Unsupported expression: {type(node).__name__}"
        )

    def _infer_binary_expression(self, node):
        left_type = self._infer_expression(node.left)
        right_type = self._infer_expression(node.right)
        operator = node.operator

        if operator in ("+", "-", "*", "/", "%"):
            if operator == "+" and (
                left_type == right_type == "String"
            ):
                return "String"

            numeric = ("Integer", "Float")

            if left_type not in numeric or right_type not in numeric:
                raise SemanticError(
                    f"Operator '{operator}' requires numeric operands"
                )

            if "Float" in (left_type, right_type) or operator == "/":
                return "Float"

            return "Integer"

        if operator in ("<", ">", "<=", ">="):
            if left_type not in ("Integer", "Float") or (
                right_type not in ("Integer", "Float")
            ):
                raise SemanticError(
                    f"Operator '{operator}' requires numeric operands"
                )

            return "Boolean"

        if operator in ("==", "!="):
            if not (
                self._compatible(left_type, right_type)
                or self._compatible(right_type, left_type)
                or "Unknown" in (left_type, right_type)
            ):
                raise SemanticError(
                    f"Incompatible types for '{operator}': "
                    f"{left_type} and {right_type}"
                )

            return "Boolean"

        if operator in ("&&", "||"):
            self._require_compatible(
                "Boolean", left_type, operator
            )
            self._require_compatible(
                "Boolean", right_type, operator
            )
            return "Boolean"

        raise SemanticError(
            f"Unsupported operator '{operator}'"
        )

    def _infer_function_call(self, node):
        if node.name not in self.functions:
            raise SemanticError(
                f"Function '{node.name}' is not declared"
            )

        function = self.functions[node.name]
        parameters = function["parameters"]

        if len(node.arguments) != len(parameters):
            raise SemanticError(
                f"Function '{node.name}' expects "
                f"{len(parameters)} arguments, "
                f"got {len(node.arguments)}"
            )

        for argument, parameter in zip(
            node.arguments, parameters
        ):
            argument_type = self._infer_expression(argument)

            self._require_compatible(
                parameter.data_type,
                argument_type,
                f"argument '{parameter.name}' "
                f"of function '{node.name}'"
            )

        return_types = function["return_types"]

        if not return_types:
            return "Unknown"

        non_void = [
            item for item in return_types if item != "Void"
        ]

        if "Void" in return_types and non_void:
            raise SemanticError(
                f"Function '{node.name}' has inconsistent return types"
            )

        if not non_void:
            return "Void"

        result_type = non_void[0]

        for item in non_void[1:]:
            if not (
                self._compatible(result_type, item)
                or self._compatible(item, result_type)
            ):
                raise SemanticError(
                    f"Function '{node.name}' has inconsistent "
                    "return types"
                )

            if item == "Float":
                result_type = "Float"

        return result_type


def analyze(program):
    """Convenience function for semantic analysis."""
    return SemanticAnalyzer().analyze(program)
