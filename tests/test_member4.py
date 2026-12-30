from dataclasses import dataclass

from src.optimizer import optimize


@dataclass
class MockInstruction:
    operation: str
    result: object = None
    arg1: object = None
    arg2: object = None


def test_constant_folding_addition():
    instructions = [
        MockInstruction("binary", "t1", 5, ("+", 3)),
        MockInstruction("print", arg1="t1"),
    ]

    result = optimize(instructions)

    assert result[0].operation == "assign"
    assert result[0].result == "t1"
    assert result[0].arg1 == 8


def test_constant_folding_multiplication():
    instructions = [
        MockInstruction("binary", "t1", 5, ("*", 2)),
	MockInstruction("print", arg1="t1")
    ]

    result = optimize(instructions)

    assert result[0].operation == "assign"
    assert result[0].arg1 == 10


def test_constant_folding_unary():
    instructions = [
        MockInstruction("unary", "t1", "!", False),
	MockInstruction("print", arg1="t1")
    ]

    result = optimize(instructions)

    assert result[0].operation == "assign"
    assert result[0].arg1 is True


def test_variable_expression_is_preserved():
    instructions = [
        MockInstruction("binary", "t1", "age", ("+", 5)),
	MockInstruction("print", arg1="t1")
    ]

    result = optimize(instructions)

    assert result[0].operation == "binary"


def test_constant_folding_chained_expressions():
    instructions = [
        MockInstruction("binary", "t1", 5, ("*", 2)),
        MockInstruction("binary", "t2", 10, ("+", "t1")),
        MockInstruction("print", arg1="t2"),
    ]

    result = optimize(instructions)

    assert result[0].operation == "assign"
    assert result[0].result == "t2"
    assert result[0].arg1 == 20

    assert result[1].operation == "print"
    assert result[1].arg1 == "t2"

def test_dead_code_elimination_removes_unused_assignment():
    instructions = [
        MockInstruction("assign", "t1", 10),
        MockInstruction("print", arg1="Hello"),
    ]

    result = optimize(instructions)

    assert len(result) == 1
    assert result[0].operation == "print"


def test_dead_code_elimination_preserves_used_assignment():
    instructions = [
        MockInstruction("assign", "t1", 10),
        MockInstruction("print", arg1="t1"),
    ]

    result = optimize(instructions)

    assert len(result) == 2
    assert result[0].operation == "assign"
    assert result[0].result == "t1"
    assert result[1].operation == "print"