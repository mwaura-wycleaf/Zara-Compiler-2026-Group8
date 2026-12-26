
from dataclasses import dataclass, field
from typing import Any, Optional


class ASTNode:
    """Base class for all Zara AST nodes."""
    pass


# -------------------------
# Program and declarations
# -------------------------

@dataclass
class Program(ASTNode):
    declarations: list[ASTNode] = field(default_factory=list)


@dataclass
class VariableDeclaration(ASTNode):
    data_type: str
    name: str
    initializer: Optional[ASTNode] = None


@dataclass
class Parameter(ASTNode):
    data_type: str
    name: str


@dataclass
class FunctionDeclaration(ASTNode):
    name: str
    parameters: list[Parameter] = field(default_factory=list)
    body: Optional[ASTNode] = None


# -------------------------
# Statements
# -------------------------

@dataclass
class Block(ASTNode):
    statements: list[ASTNode] = field(default_factory=list)


@dataclass
class Assignment(ASTNode):
    name: str
    value: ASTNode


@dataclass
class IfStatement(ASTNode):
    condition: ASTNode
    then_branch: Block
    else_branch: Optional[Block] = None


@dataclass
class ForStatement(ASTNode):
    initializer: Optional[ASTNode]
    condition: Optional[ASTNode]
    update: Optional[ASTNode]
    body: Block


@dataclass
class DoWhileStatement(ASTNode):
    body: Block
    condition: ASTNode


@dataclass
class ReturnStatement(ASTNode):
    value: Optional[ASTNode] = None


@dataclass
class ExpressionStatement(ASTNode):
    expression: ASTNode


# -------------------------
# Expressions
# -------------------------

@dataclass
class BinaryExpression(ASTNode):
    left: ASTNode
    operator: str
    right: ASTNode


@dataclass
class UnaryExpression(ASTNode):
    operator: str
    operand: ASTNode


@dataclass
class Literal(ASTNode):
    value: Any


@dataclass
class Identifier(ASTNode):
    name: str


@dataclass
class ArrayLiteral(ASTNode):
    elements: list[ASTNode] = field(default_factory=list)


@dataclass
class FunctionCall(ASTNode):
    name: str
    arguments: list[ASTNode] = field(default_factory=list)
