
import pytest

from src.codegen import (
    CodeGenerator,
    CodeGenerationError,
    AssemblyResult,
    generate_code,
)
from types import SimpleNamespace


def TACInstruction(operation, result=None, arg1=None, arg2=None):
    return SimpleNamespace(
        operation=operation,
        result=result,
        arg1=arg1,
        arg2=arg2,
    )


def TACResult(instructions, temporary_count=0, label_count=0):
    return SimpleNamespace(
        instructions=instructions,
        temporary_count=temporary_count,
        label_count=label_count,
    )


def test_assignment_generation():
    tac = [TACInstruction("assign", result="x", arg1=10)]

    result = generate_code(tac)

    assert "LOAD R1, 10" in result.instructions
    assert "STORE x, R1" in result.instructions


def test_binary_addition_generation():
    tac = [
        TACInstruction(
            "binary",
            result="t1",
            arg1=5,
            arg2=("+", 3),
        )
    ]

    result = generate_code(tac)

    assert "ADD R1, 3" in result.instructions
    assert "STORE t1, R1" in result.instructions


def test_binary_multiplication_generation():
    tac = [
        TACInstruction(
            "binary",
            result="t1",
            arg1=4,
            arg2=("*", 5),
        )
    ]

    result = generate_code(tac)

    assert "MUL R1, 5" in result.instructions


def test_label_and_jump_generation():
    tac = [
        TACInstruction("label", result="L1"),
        TACInstruction("goto", result="L1"),
    ]

    result = generate_code(tac)

    assert "L1:" in result.instructions
    assert "JMP L1" in result.instructions


def test_conditional_jump_generation():
    tac = [
        TACInstruction("if_false", result="L1", arg1="condition"),
        TACInstruction("if_true", result="L2", arg1="condition"),
    ]

    result = generate_code(tac)

    assert "JZ R1, L1" in result.instructions
    assert "JNZ R1, L2" in result.instructions


def test_function_call_generation():
    tac = [
        TACInstruction("param", arg1=10),
        TACInstruction("call", result="t1", arg1="calculate", arg2=1),
        TACInstruction("call_void", arg1="display", arg2=0),
    ]

    result = generate_code(tac)

    assert "PUSH 10" in result.instructions
    assert "CALL calculate, 1" in result.instructions
    assert "STORE t1, R0" in result.instructions
    assert "CALL display, 0" in result.instructions


def test_return_generation():
    tac = [
        TACInstruction("return", arg1="x"),
        TACInstruction("return"),
    ]

    result = generate_code(tac)

    assert "LOAD R0, x" in result.instructions
    assert result.instructions.count("RET") == 2


def test_array_generation():
    tac = [
        TACInstruction("array", result="t1", arg1="10, 20, 30")
    ]

    result = generate_code(tac)

    assert "ALLOC_ARRAY t1, [10, 20, 30]" in result.instructions


def test_unary_generation():
    tac = [
        TACInstruction("unary", result="t1", arg1="-", arg2=5)
    ]

    result = generate_code(tac)

    assert "NEG R1" in result.instructions
    assert "STORE t1, R1" in result.instructions


def test_declaration_generation():
    tac = [TACInstruction("declare", result="x")]

    result = generate_code(tac)

    assert "ALLOC x" in result.instructions


def test_function_definition_generation():
    tac = [
        TACInstruction("function", result="calculate"),
        TACInstruction("end_function", result="calculate"),
    ]

    result = generate_code(tac)

    assert "FUNC calculate" in result.instructions
    assert "END_FUNC calculate" in result.instructions


def test_comment_generation():
    tac = [TACInstruction("comment", arg1="Test comment")]

    result = generate_code(tac)

    assert "; Test comment" in result.instructions


def test_unsupported_operation():
    tac = [TACInstruction("unknown_operation")]

    with pytest.raises(CodeGenerationError):
        generate_code(tac)


def test_unsupported_binary_operator():
    tac = [
        TACInstruction(
            "binary",
            result="t1",
            arg1=5,
            arg2=("%", 2),
        )
    ]

    with pytest.raises(CodeGenerationError):
        generate_code(tac)


def test_invalid_input():
    with pytest.raises(CodeGenerationError):
        generate_code("invalid input")


def test_assembly_result_string():
    result = AssemblyResult(["LOAD R1, 10", "RET"])

    assert str(result) == "LOAD R1, 10\nRET"
    assert result.to_list() == ["LOAD R1, 10", "RET"]


def test_tac_result_input():
    tac = TACResult(
        instructions=[
            TACInstruction("assign", result="x", arg1=20)
        ],
        temporary_count=0,
        label_count=0,
    )

    result = generate_code(tac)

    assert "STORE x, R1" in result.instructions

@pytest.mark.parametrize(
    "operator, expected",
    [
        ("+", "ADD"),
        ("-", "SUB"),
        ("*", "MUL"),
        ("/", "DIV"),
        (">", "GT"),
        ("<", "LT"),
        (">=", "GTE"),
        ("<=", "LTE"),
        ("==", "EQ"),
        ("!=", "NE"),
        ("and", "AND"),
        ("or", "OR"),
    ],
)
def test_all_binary_operators(operator, expected):
    tac = [
        TACInstruction(
            "binary",
            result="t1",
            arg1=10,
            arg2=(operator, 5),
        )
    ]

    result = generate_code(tac)

    assert f"{expected} R1, 5" in result.instructions


@pytest.mark.parametrize(
    "operator, expected",
    [
        ("-", "NEG"),
        ("+", "POS"),
        ("!", "NOT"),
        ("not", "NOT"),
    ],
)
def test_all_unary_operators(operator, expected):
    tac = [
        TACInstruction(
            "unary",
            result="t1",
            arg1=operator,
            arg2=10,
        )
    ]

    result = generate_code(tac)

    assert f"{expected} R1" in result.instructions


def test_empty_tac_input():
    result = generate_code([])

    assert result.instructions == []


def test_generator_can_be_reused():
    generator = CodeGenerator()

    first = generator.generate([
        TACInstruction("assign", result="x", arg1=10)
    ])

    second = generator.generate([
        TACInstruction("assign", result="y", arg1=20)
    ])

    assert "STORE x, R1" in first.instructions
    assert "STORE y, R1" in second.instructions
    assert "STORE x, R1" not in second.instructions
def test_instruction_missing_required_field():
    invalid_instruction = SimpleNamespace(
        operation="assign",
        result="x",
        arg1="5"
    )

    generator = CodeGenerator()

    with pytest.raises(CodeGenerationError, match="missing required fields"):
        generator.translate_instruction(invalid_instruction)


def test_binary_instruction_with_invalid_operands():
    instruction = TACInstruction(
        "binary",
        result="t1",
        arg1="a",
        arg2=("+",)
    )

    generator = CodeGenerator()

    with pytest.raises(CodeGenerationError):
        generator.translate_instruction(instruction)
    
def test_unary_instruction_missing_operator():
    instruction = TACInstruction(
        "unary",
        result="t1",
        arg1=None,
        arg2="x"
    )

    with pytest.raises(CodeGenerationError, match="missing operator"):
        CodeGenerator().translate_instruction(instruction)

def test_unary_instruction_missing_operand():
    instruction = TACInstruction(
        "unary",
        result="t1",
        arg1="-",
        arg2=None
    )

    with pytest.raises(CodeGenerationError, match="missing operand"):
        CodeGenerator().translate_instruction(instruction)

def test_function_call_missing_name():
    instruction = TACInstruction(
        "call",
        result="t1",
        arg1=None,
        arg2=2
    )

    with pytest.raises(CodeGenerationError, match="missing function name"):
        CodeGenerator().translate_instruction(instruction)

def test_void_function_call_missing_name():
    instruction = TACInstruction(
        "call_void",
        arg1="",
        arg2=1
    )

    with pytest.raises(CodeGenerationError, match="missing function name"):
        CodeGenerator().translate_instruction(instruction)

def test_array_instruction_missing_name():
    instruction = TACInstruction(
        "array",
        result=None,
        arg1=5
    )

    with pytest.raises(CodeGenerationError, match="missing array name"):
        CodeGenerator().translate_instruction(instruction)

def test_array_instruction_missing_size():
    instruction = TACInstruction(
        "array",
        result="numbers",
        arg1=None
    )

    with pytest.raises(CodeGenerationError, match="missing array size"):
        CodeGenerator().translate_instruction(instruction)