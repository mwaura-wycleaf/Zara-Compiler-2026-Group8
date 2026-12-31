"""Parser tests (Member 2, Week 3). Run: pytest tests/"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from ast_nodes import (  # noqa: E402
    ArrayDecl, Assign, BinaryOp, Block, Call, ClassDecl, DoWhile, ExprStmt,
    For, FunctionDecl, Identifier, If, Index, IntLiteral, MemberAccess,
    NewObject, Return, StackDecl, UnaryOp, VarDecl,
)
from recursive_parser import parse  # noqa: E402

SAMPLES = os.path.join(os.path.dirname(__file__), "..", "samples")


def expr(source):
    """Parse `source` as the initialiser of a variable and return the tree."""
    program, errors = parse(f"int v = {source};")
    assert errors == [], errors
    return program.items[0].init


# ------------------------------------------------------------- expressions

def test_precedence_mul_over_add():
    e = expr("a + b * 2")
    assert isinstance(e, BinaryOp) and e.op == "+"
    assert isinstance(e.right, BinaryOp) and e.right.op == "*"


def test_comparison_looser_than_addition():
    e = expr("x > 1 + 2")                       # x > (1 + 2)
    assert e.op == ">" and e.right.op == "+"


def test_subtraction_is_left_associative():
    e = expr("10 - 4 - 3")                      # (10 - 4) - 3
    assert e.op == "-" and e.left.op == "-"
    assert isinstance(e.right, IntLiteral) and e.right.value == 3


def test_assignment_is_right_associative():
    program, errors = parse("void f() { a = b = 5; }")
    assert errors == []
    stmt = program.items[0].body.statements[0]
    assert isinstance(stmt.expr, Assign)
    assert isinstance(stmt.expr.value, Assign)  # a = (b = 5)


def test_unary_minus_binds_tighter_than_multiply():
    e = expr("-x * 2")                          # (-x) * 2
    assert e.op == "*" and isinstance(e.left, UnaryOp)


def test_double_unary_and_subtraction():
    e = expr("2 - -3")
    assert e.op == "-" and isinstance(e.right, UnaryOp)


def test_parentheses_override_precedence():
    e = expr("(1 + 2) * 3")
    assert e.op == "*" and e.left.op == "+"


def test_equality_loosest_binary():
    e = expr("a + 1 == b * 2")
    assert e.op == "==" and e.left.op == "+" and e.right.op == "*"


def test_call_index_member_new():
    assert isinstance(expr("f(1, 2)"), Call)
    assert isinstance(expr("nums[3]"), Index)
    assert isinstance(expr("p.x"), MemberAccess)
    assert isinstance(expr("new Dog()"), NewObject)
    c = expr("s.push(1)")
    assert isinstance(c, Call) and isinstance(c.callee, MemberAccess)


# -------------------------------------------------------------- statements

def test_declarations():
    program, errors = parse(
        'int x = 5; float p; string n = "Zara"; array int a[10]; stack float h;'
    )
    assert errors == []
    kinds = [type(i) for i in program.items]
    assert kinds == [VarDecl, VarDecl, VarDecl, ArrayDecl, StackDecl]
    assert program.items[3].size == 10 and program.items[3].element_type == "int"


def test_if_else_and_dangling_else():
    program, errors = parse("void f() { if (a) if (b) x = 1; else x = 2; }")
    assert errors == []
    outer = program.items[0].body.statements[0]
    assert isinstance(outer, If) and outer.else_branch is None
    assert isinstance(outer.then_branch, If)            # else binds to inner if
    assert outer.then_branch.else_branch is not None


def test_do_while():
    program, errors = parse("void f() { do { x = x - 1; } while (x > 0); }")
    assert errors == []
    assert isinstance(program.items[0].body.statements[0], DoWhile)


def test_for_loop_with_declaration_init():
    program, errors = parse("void f() { for (int i = 0; i < 5; i = i + 1) { } }")
    assert errors == []
    loop = program.items[0].body.statements[0]
    assert isinstance(loop, For) and isinstance(loop.init, VarDecl)
    assert loop.condition.op == "<"


def test_for_loop_with_empty_clauses():
    program, errors = parse("void f() { for (;;) { } }")
    assert errors == []
    loop = program.items[0].body.statements[0]
    assert loop.init is None and loop.condition is None and loop.update is None


def test_return_with_and_without_value():
    program, errors = parse("int f() { return 1; } void g() { return; }")
    assert errors == []
    assert program.items[0].body.statements[0].value is not None
    assert program.items[1].body.statements[0].value is None


# -------------------------------------------------- subprograms and classes

def test_function_with_parameters():
    program, errors = parse("int add(int a, int b) { return a + b; }")
    assert errors == []
    f = program.items[0]
    assert isinstance(f, FunctionDecl) and f.return_type == "int"
    assert [(p.type_name, p.name) for p in f.params] == [("int", "a"), ("int", "b")]


def test_class_with_inheritance():
    program, errors = parse(
        "class Animal { int legs; int speak() { return 1; } }"
        "class Dog extends Animal { int bark() { return legs; } }"
    )
    assert errors == []
    animal, dog = program.items
    assert isinstance(animal, ClassDecl) and animal.parent is None
    assert dog.parent == "Animal" and len(dog.members) == 1


def test_object_declaration_with_class_type():
    program, errors = parse("void f() { Dog d = new Dog(); d.bark(); }")
    assert errors == []
    decl, call = program.items[0].body.statements
    assert isinstance(decl, VarDecl) and decl.type_name == "Dog"
    assert isinstance(call, ExprStmt)


# ----------------------------------------------------------- invalid input

def errors_of(source):
    _, errors = parse(source)
    return errors


def test_missing_identifier():
    assert any("expected a variable name" in e for e in errors_of("int = 5;"))


def test_array_missing_element_type():
    assert errors_of("array nums[10];")


def test_stack_with_size_rejected():
    assert errors_of("stack float s[3];")


def test_missing_expression():
    assert any("expected an expression" in e for e in errors_of("int x = ;"))


def test_missing_semicolon():
    assert any("expected ';'" in e for e in errors_of("int x = 3\nfloat y;"))


def test_missing_closing_paren():
    assert errors_of("void f() { if (x > 1 { x = 2; } }")


def test_invalid_assignment_target():
    assert any("invalid assignment target" in e for e in errors_of("void f() { 5 = x; }"))


def test_void_variable_rejected():
    assert errors_of("void x;")


def test_unclosed_block():
    assert errors_of("void f() { int x = 1;")


def test_recovery_reports_several_errors():
    errs = errors_of("int = 5;\nint y = ;\nfloat ok = 1.0;\n")
    assert len(errs) == 2                      # one per bad line, no cascade


def test_parser_terminates_on_garbage():
    errors_of("}}} ))) ;;; class class")       # must not loop forever


def test_lexical_errors_are_included():
    errs = errors_of("int x = 5 @ 3;")
    assert any("illegal character" in e for e in errs)


# ------------------------------------------------------------ sample files

def test_week3_sample_parses_cleanly():
    with open(os.path.join(SAMPLES, "week3.zara"), encoding="utf-8") as f:
        program, errors = parse(f.read())
    assert errors == []
    assert len(program.items) > 10


def test_week3_error_sample_reports_errors():
    with open(os.path.join(SAMPLES, "week3_errors.zara"), encoding="utf-8") as f:
        _, errors = parse(f.read())
    assert len(errors) == 6