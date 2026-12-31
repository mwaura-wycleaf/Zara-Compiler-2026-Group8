# Owner: Member 2
# Week 3: AST node classes (shared, push this early)
"""AST node classes for Zara (Week 3).

The parser builds a tree of these nodes. Later phases (semantic analysis,
translation, TAC generation) walk the tree. Every node records the source
line so errors can point at the right place.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Node:
    line: int = field(default=0, kw_only=True)


# ---------------------------------------------------------------- expressions

@dataclass
class Expr(Node):
    pass


@dataclass
class IntLiteral(Expr):
    value: int


@dataclass
class FloatLiteral(Expr):
    value: float


@dataclass
class StringLiteral(Expr):
    value: str                      # without the surrounding quotes


@dataclass
class Identifier(Expr):
    name: str


@dataclass
class UnaryOp(Expr):
    op: str                         # "-"
    operand: Expr


@dataclass
class BinaryOp(Expr):
    op: str                         # + - * / > < ==
    left: Expr
    right: Expr


@dataclass
class Assign(Expr):
    target: Expr                    # Identifier, Index or MemberAccess
    value: Expr


@dataclass
class Call(Expr):
    callee: Expr                    # Identifier (function) or MemberAccess (method)
    args: list[Expr]


@dataclass
class Index(Expr):
    target: Expr
    index: Expr


@dataclass
class MemberAccess(Expr):
    target: Expr
    name: str


@dataclass
class NewObject(Expr):
    class_name: str
    args: list[Expr]


# ----------------------------------------------------------------- statements

@dataclass
class Stmt(Node):
    pass


@dataclass
class VarDecl(Stmt):
    type_name: str                  # "int", "float", "string" or a class name
    name: str
    init: Optional[Expr] = None


@dataclass
class ArrayDecl(Stmt):
    element_type: str
    name: str
    size: int


@dataclass
class StackDecl(Stmt):
    element_type: str
    name: str


@dataclass
class Block(Stmt):
    statements: list[Stmt]


@dataclass
class If(Stmt):
    condition: Expr
    then_branch: Stmt
    else_branch: Optional[Stmt] = None


@dataclass
class DoWhile(Stmt):
    body: Stmt
    condition: Expr


@dataclass
class For(Stmt):
    init: Optional[Stmt]            # VarDecl, ExprStmt or None
    condition: Optional[Expr]
    update: Optional[Expr]
    body: Stmt


@dataclass
class Return(Stmt):
    value: Optional[Expr] = None


@dataclass
class ExprStmt(Stmt):
    expr: Expr


# ---------------------------------------------------- subprograms and classes

@dataclass
class Param(Node):
    type_name: str
    name: str


@dataclass
class FunctionDecl(Node):
    return_type: str                # "int", "float", "string", "void" or a class name
    name: str
    params: list[Param]
    body: Block


@dataclass
class ClassDecl(Node):
    name: str
    parent: Optional[str]           # name after "extends", or None
    members: list[Node]             # VarDecl / ArrayDecl / StackDecl / FunctionDecl


@dataclass
class Program(Node):
    items: list[Node]               # declarations, FunctionDecl, ClassDecl


# -------------------------------------------------------------------- printing

def dump(node, indent: int = 0) -> str:
    """Readable tree for demos and tests."""
    pad = "  " * indent
    if isinstance(node, list):
        return "".join(dump(n, indent) for n in node)
    if not isinstance(node, Node):
        return f"{pad}{node!r}\n"
    out = f"{pad}{type(node).__name__}\n"
    for name, value in vars(node).items():
        if name == "line":
            continue
        if isinstance(value, (Node, list)):
            out += f"{pad}  {name}:\n" + dump(value, indent + 2)
        else:
            out += f"{pad}  {name} = {value!r}\n"
    return out


if __name__ == "__main__":
    # a + b * 2  built by hand, to see what the tree looks like
    tree = BinaryOp("+", Identifier("a"), BinaryOp("*", Identifier("b"), IntLiteral(2)))
    print(dump(tree))