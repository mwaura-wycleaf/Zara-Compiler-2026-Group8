
# Owner: Member 3
# Week 6: Syntax-directed translation

from dataclasses import dataclass, field
from typing import Any

from src.ast_nodes import (
    Program,
    VariableDeclaration,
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


@dataclass
class SDTInstruction:
    """Represents one structured syntax-directed translation instruction."""

    operation: str
    attributes: dict[str, Any] = field(default_factory=dict)

    def __repr__(self):
        return (
            f"SDTInstruction(operation={self.operation!r}, "
            f"attributes={self.attributes!r})"
        )


@dataclass
class ExpressionAttribute:
    """Synthesized attributes produced by expression translation."""

    value: Any
    data_type: str


@dataclass
class TranslationResult:
    """Contains the complete SDT translation result."""

    instructions: list[SDTInstruction]
    temporary_count: int

    def to_list(self):
        """Convert instructions into dictionaries."""

        return [
            {
                "operation": instruction.operation,
                **instruction.attributes,
            }
            for instruction in self.instructions
        ]


class SDTError(Exception):
    """Raised when an unsupported AST node is encountered."""

    pass


class SyntaxDirectedTranslator:
    """
    Syntax-directed translator for the Zara programming language.

    Translates the existing AST into a structured intermediate
    representation that can be consumed by the Week 7 TAC generator.
    """

    def __init__(self):
        self.instructions = []
        self.temp_count = 0
        self.scopes = [{}]

    # --------------------------------
    # General helper methods
    # --------------------------------

    def new_temp(self):
        """Generate a unique temporary variable."""

        self.temp_count += 1
        return f"t{self.temp_count}"

    def emit(self, operation, **attributes):
        """Add an instruction to the current instruction list."""

        instruction = SDTInstruction(operation, attributes)
        self.instructions.append(instruction)

        return instruction

    def push_scope(self):
        """Create a new variable scope."""

        self.scopes.append({})

    def pop_scope(self):
        """Remove the current variable scope."""

        if len(self.scopes) > 1:
            self.scopes.pop()

    def declare_type(self, name, data_type):
        """Register a variable's declared type."""

        self.scopes[-1][name] = data_type

    def lookup_type(self, name):
        """Find a variable's type in the available scopes."""

        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]

        return "Unknown"

    # --------------------------------
    # Public translation interface
    # --------------------------------

    def translate(self, program):
        """
        Translate a complete Zara Program AST.

        Returns:
            TranslationResult containing instructions and
            the number of temporary variables generated.
        """

        if not isinstance(program, Program):
            raise SDTError(
                "translate() expects a Program AST node."
            )

        self.instructions = []
        self.temp_count = 0
        self.scopes = [{}]

        for declaration in program.declarations:
            self.translate_statement(declaration)

        return TranslationResult(
            instructions=self.instructions,
            temporary_count=self.temp_count,
        )

    # --------------------------------
    # Statement translation
    # --------------------------------

    def translate_statement(self, node):

        # Variable declaration
        if isinstance(node, VariableDeclaration):

            self.declare_type(
                node.name,
                node.data_type
            )

            initializer = None

            if node.initializer is not None:
                initializer = self.translate_expression(
                    node.initializer
                )

            self.emit(
                "declare",
                name=node.name,
                data_type=node.data_type,
                initializer=(
                    initializer.value
                    if initializer is not None
                    else None
                ),
            )

        # Assignment
        elif isinstance(node, Assignment):

            value = self.translate_expression(node.value)

            self.emit(
                "assign",
                name=node.name,
                value=value.value,
                data_type=self.lookup_type(node.name),
            )

        # Function declaration
        elif isinstance(node, FunctionDeclaration):

            self.translate_function(node)

        # Block
        elif isinstance(node, Block):

            self.translate_block(node)

        # If statement
        elif isinstance(node, IfStatement):

            self.translate_if(node)

        # For loop
        elif isinstance(node, ForStatement):

            self.translate_for(node)

        # Do-while loop
        elif isinstance(node, DoWhileStatement):

            self.translate_do_while(node)

        # Return statement
        elif isinstance(node, ReturnStatement):

            value = None

            if node.value is not None:
                value = self.translate_expression(
                    node.value
                ).value

            self.emit(
                "return",
                value=value,
            )

        # Expression statement
        elif isinstance(node, ExpressionStatement):

            expression = self.translate_expression(
                node.expression
            )

            self.emit(
                "expression",
                value=expression.value,
                data_type=expression.data_type,
            )

        else:
            raise SDTError(
                f"Unsupported statement node: {type(node).__name__}"
            )

    # --------------------------------
    # Block translation
    # --------------------------------

    def translate_block(self, block):
        """Translate statements inside a block using a local scope."""

        self.push_scope()

        for statement in block.statements:
            self.translate_statement(statement)

        self.pop_scope()

    # --------------------------------
    # Function translation
    # --------------------------------

    def translate_function(self, function):
        """Translate a function declaration and its body."""

        self.push_scope()

        parameters = []

        for parameter in function.parameters:

            self.declare_type(
                parameter.name,
                parameter.data_type
            )

            parameters.append({
                "name": parameter.name,
                "data_type": parameter.data_type,
            })

        previous_instructions = self.instructions

        self.instructions = []

        if function.body is not None:
            self.translate_block(function.body)

        body_instructions = self.instructions

        self.instructions = previous_instructions

        self.emit(
            "function",
            name=function.name,
            parameters=parameters,
            body=body_instructions,
        )

        self.pop_scope()

    # --------------------------------
    # If-else translation
    # --------------------------------

    def translate_if(self, statement):
        """Translate an if-else statement."""

        condition = self.translate_expression(
            statement.condition
        )

        previous_instructions = self.instructions

        # Translate the if branch.
        self.instructions = []

        self.translate_block(statement.then_branch)

        then_instructions = self.instructions

        # Translate the else branch.
        else_instructions = []

        if statement.else_branch is not None:

            self.instructions = []

            self.translate_block(statement.else_branch)

            else_instructions = self.instructions

        self.instructions = previous_instructions

        self.emit(
            "if",
            condition=condition.value,
            then_body=then_instructions,
            else_body=else_instructions,
        )

    # --------------------------------
    # For-loop translation
    # --------------------------------

    def translate_for(self, statement):
        """Translate a for loop into structured instructions."""

        previous_instructions = self.instructions

        self.instructions = []

        self.push_scope()

        # Translate initialization.
        if statement.initializer is not None:
            self.translate_statement(statement.initializer)

        initializer_instructions = self.instructions

        # Translate condition.
        self.instructions = []

        condition = None

        if statement.condition is not None:
            condition = self.translate_expression(
                statement.condition
            ).value

        condition_instructions = self.instructions

        # Translate update.
        self.instructions = []

        if statement.update is not None:

            if isinstance(statement.update, Assignment):
                self.translate_statement(statement.update)

            else:
                self.translate_expression(statement.update)

        update_instructions = self.instructions

        # Translate loop body.
        self.instructions = []

        self.translate_block(statement.body)

        body_instructions = self.instructions

        self.pop_scope()

        self.instructions = previous_instructions

        self.emit(
            "for",
            initializer=initializer_instructions,
            condition_instructions=condition_instructions,
            condition=condition,
            update=update_instructions,
            body=body_instructions,
        )

    # --------------------------------
    # Do-while translation
    # --------------------------------

   
    def translate_do_while(self, statement):
        """Translate a do-while loop."""

        previous_instructions = self.instructions
        self.instructions = []

        self.translate_block(statement.body)
        body_instructions = self.instructions

        # Translate the condition separately.
        self.instructions = []

        condition = self.translate_expression(
            statement.condition
        ).value

        condition_instructions = self.instructions

        self.instructions = previous_instructions

        self.emit(
            "do_while",
            body=body_instructions,
            condition_instructions=condition_instructions,
            condition=condition,
        )

    # --------------------------------
    # Expression translation
    # --------------------------------

    def translate_expression(self, node):

        # Literal values
        if isinstance(node, Literal):

            if isinstance(node.value, bool):
                data_type = "Boolean"

            elif isinstance(node.value, int):
                data_type = "Integer"

            elif isinstance(node.value, float):
                data_type = "Float"

            elif isinstance(node.value, str):
                data_type = "String"

            else:
                data_type = "Unknown"

            return ExpressionAttribute(
                value=node.value,
                data_type=data_type,
            )

        # Identifiers
        if isinstance(node, Identifier):

            return ExpressionAttribute(
                value=node.name,
                data_type=self.lookup_type(node.name),
            )

        # Binary expressions
        if isinstance(node, BinaryExpression):

            left = self.translate_expression(node.left)

            right = self.translate_expression(node.right)

            result_type = self.infer_binary_type(
                node.operator,
                left.data_type,
                right.data_type,
            )

            temporary = self.new_temp()

            self.emit(
                "binary",
                operator=node.operator,
                left=left.value,
                right=right.value,
                result=temporary,
                data_type=result_type,
            )

            return ExpressionAttribute(
                value=temporary,
                data_type=result_type,
            )

        # Unary expressions
        if isinstance(node, UnaryExpression):

            operand = self.translate_expression(
                node.operand
            )

            temporary = self.new_temp()

            if node.operator in ("!", "not"):
                result_type = "Boolean"
            else:
                result_type = operand.data_type

            self.emit(
                "unary",
                operator=node.operator,
                operand=operand.value,
                result=temporary,
                data_type=result_type,
            )

            return ExpressionAttribute(
                value=temporary,
                data_type=result_type,
            )

        # Array literals
        if isinstance(node, ArrayLiteral):

            elements = []

            for element in node.elements:

                translated = self.translate_expression(element)

                elements.append(translated.value)

            temporary = self.new_temp()

            self.emit(
                "array",
                elements=elements,
                result=temporary,
                data_type="Array",
            )

            return ExpressionAttribute(
                value=temporary,
                data_type="Array",
            )

        # Function calls
        if isinstance(node, FunctionCall):

            arguments = []

            for argument in node.arguments:

                translated = self.translate_expression(argument)

                arguments.append(translated.value)

            temporary = self.new_temp()

            self.emit(
                "call",
                name=node.name,
                arguments=arguments,
                result=temporary,
            )

            return ExpressionAttribute(
                value=temporary,
                data_type="Unknown",
            )

        raise SDTError(
            f"Unsupported expression node: {type(node).__name__}"
        )

    # --------------------------------
    # Type inference
    # --------------------------------

    @staticmethod
    def infer_binary_type(operator, left_type, right_type):
        """Infer the result type of a binary expression."""

        comparison_operators = {
            "==",
            "!=",
            "<",
            ">",
            "<=",
            ">=",
            "&&",
            "||",
            "and",
            "or",
        }

        if operator in comparison_operators:
            return "Boolean"

        arithmetic_operators = {
            "+",
            "-",
            "*",
            "/",
            "%",
        }

        if operator in arithmetic_operators:

            if (
                left_type == "Float"
                or right_type == "Float"
            ):
                return "Float"

            if (
                left_type == "Integer"
                and right_type == "Integer"
            ):
                return "Integer"

        return "Unknown"


# --------------------------------
# Convenience function
# --------------------------------

def translate(program):
    """
    Translate a Zara Program AST.

    Example:
        ast = parse("Integer age = 21;")
        result = translate(ast)
    """

    translator = SyntaxDirectedTranslator()

    return translator.translate(program)
