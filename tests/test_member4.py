from dataclasses import dataclass

from src.optimizer import optimize, Optimizer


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
def test_loop_invariants_detect_constant_expression():
    instructions = [
        MockInstruction("label", "L1"),
        MockInstruction("binary", "t1", 5, ("+", 3)),
        MockInstruction("binary", "t2", "i", ("*", 2)),
        MockInstruction("assign", "i", "t3"),
        MockInstruction("goto", "L1"),
    ]

    result = Optimizer._loop_invariants(instructions, 0, 4)

    assert len(result) == 1
    assert result[0].result == "t1"


def test_loop_invariants_detect_dependent_expressions():
    instructions = [
        MockInstruction("label", "L1"),
        MockInstruction("binary", "t1", 5, ("+", 3)),
        MockInstruction("binary", "t2", "t1", ("*", 4)),
        MockInstruction("goto", "L1"),
    ]

    result = Optimizer._loop_invariants(instructions, 0, 3)

    assert len(result) == 2
    assert result[0].result == "t1"
    assert result[1].result == "t2"


def test_loop_invariants_reject_changing_dependencies():
    instructions = [
        MockInstruction("label", "L1"),
        MockInstruction("binary", "t1", "i", ("+", 1)),
        MockInstruction("binary", "t2", "t1", ("*", 4)),
        MockInstruction("assign", "i", "t1"),
        MockInstruction("goto", "L1"),
    ]

    result = Optimizer._loop_invariants(instructions, 0, 4)

    assert len(result) == 0
def test_find_loops_detects_backward_jump():
    instructions = [
        MockInstruction("assign", "i", 0),
        MockInstruction("label", "L1"),
        MockInstruction("binary", "t1", "i", ("+", 1)),
        MockInstruction("assign", "i", "t1"),
        MockInstruction("goto", "L1"),
        MockInstruction("label", "L2"),
    ]

    result = Optimizer._find_loops(instructions)

    assert result == [(1, 4)]
def test_loop_invariant_code_motion_moves_invariant_outside_loop():
    instructions = [
        MockInstruction("assign", "i", 0),
        MockInstruction("label", "L1"),
        MockInstruction("binary", "t1", 5, ("+", 3)),
        MockInstruction("binary", "t2", "i", ("*", 2)),
        MockInstruction("assign", "i", "t2"),
        MockInstruction("goto", "L1"),
        MockInstruction("label", "L2"),
    ]

    result = Optimizer._loop_invariant_code_motion(instructions)

    label_index = next(
        index for index, instruction in enumerate(result)
        if instruction.operation == "label"
        and instruction.result == "L1"
    )

    t1_index = next(
        index for index, instruction in enumerate(result)
        if instruction.result == "t1"
    )

    t2_index = next(
        index for index, instruction in enumerate(result)
        if instruction.result == "t2"
    )

    assert t1_index < label_index
    assert t2_index > label_index


def test_loop_invariant_code_motion_moves_dependent_invariants():
    instructions = [
        MockInstruction("assign", "i", 0),
        MockInstruction("label", "L1"),
        MockInstruction("binary", "t1", 5, ("+", 3)),
        MockInstruction("binary", "t2", "t1", ("*", 4)),
        MockInstruction("binary", "t3", "i", ("+", 1)),
        MockInstruction("assign", "i", "t3"),
        MockInstruction("goto", "L1"),
        MockInstruction("label", "L2"),
    ]

    result = Optimizer._loop_invariant_code_motion(instructions)

    label_index = next(
        index for index, instruction in enumerate(result)
        if instruction.operation == "label"
        and instruction.result == "L1"
    )

    t1_index = next(
        index for index, instruction in enumerate(result)
        if instruction.result == "t1"
    )

    t2_index = next(
        index for index, instruction in enumerate(result)
        if instruction.result == "t2"
    )

    t3_index = next(
        index for index, instruction in enumerate(result)
        if instruction.result == "t3"
    )

    assert t1_index < label_index
    assert t2_index < label_index
    assert t1_index < t2_index
    assert t3_index > label_index

def test_optimizer_pipeline_runs_loop_invariant_code_motion():
    instructions = [
        MockInstruction("assign", "i", 0),
        MockInstruction("label", "L1"),
        MockInstruction("binary", "t1", 5, ("+", 3)),
        MockInstruction("binary", "t2", "i", ("*", 2)),
        MockInstruction("assign", "i", "t2"),
        MockInstruction("goto", "L1"),
        MockInstruction("label", "L2"),
        MockInstruction("print", arg1="t1"),
    ]

    result = optimize(instructions)

    label_index = next(
        index for index, instruction in enumerate(result)
        if instruction.operation == "label"
        and instruction.result == "L1"
    )

    t1_index = next(
        index for index, instruction in enumerate(result)
        if instruction.result == "t1"
    )

    assert t1_index < label_index
def test_constant_folding_respects_loop_boundaries():
    instructions = [
        MockInstruction("assign", "i", 0),
        MockInstruction("label", "L1"),
        MockInstruction("binary", "t1", "i", ("<", 10)),
        MockInstruction("assign", "i", 5),
        MockInstruction("goto", "L1"),
    ]

    result = Optimizer._constant_folding(instructions)

    condition = next(
        instruction for instruction in result
        if instruction.result == "t1"
    )

    assert condition.operation == "binary"


def test_dead_code_elimination_preserves_loop_variable_updates():
    instructions = [
        MockInstruction("label", "L1"),
        MockInstruction("binary", "t1", "i", ("+", 1)),
        MockInstruction("assign", "i", "t1"),
        MockInstruction("goto", "L1"),
    ]

    result = Optimizer._dead_code_elimination(instructions)

    update = next(
        (
            instruction for instruction in result
            if instruction.operation == "assign"
            and instruction.result == "i"
        ),
        None,
    )

    assert update is not None

def test_dead_code_elimination_preserves_branch_assignments():
    instructions = [
        MockInstruction("if_false", "L1", "condition"),
        MockInstruction("assign", "x", 10),
        MockInstruction("goto", "L2"),
        MockInstruction("label", "L1"),
        MockInstruction("assign", "x", 20),
        MockInstruction("label", "L2"),
        MockInstruction("print", arg1="x"),
    ]

    result = Optimizer._dead_code_elimination(instructions)

    assignments = [
        instruction
        for instruction in result
        if instruction.operation == "assign"
        and instruction.result == "x"
    ]

    assert len(assignments) == 2
def test_dead_code_elimination_removes_overwritten_variable_assignment():
    instructions = [
        MockInstruction("assign", "x", 10),
        MockInstruction("assign", "x", 20),
        MockInstruction("print", arg1="x"),
    ]

    result = Optimizer._dead_code_elimination(instructions)

    assignments = [
        instruction
        for instruction in result
        if instruction.operation == "assign"
        and instruction.result == "x"
    ]

    assert len(assignments) == 1
    assert assignments[0].arg1 == 20


def test_dead_code_elimination_preserves_assignment_used_before_overwrite():
    instructions = [
        MockInstruction("assign", "x", 10),
        MockInstruction("print", arg1="x"),
        MockInstruction("assign", "x", 20),
    ]

    result = Optimizer._dead_code_elimination(instructions)

    assignments = [
        instruction
        for instruction in result
        if instruction.operation == "assign"
        and instruction.result == "x"
    ]

    assert len(assignments) == 2