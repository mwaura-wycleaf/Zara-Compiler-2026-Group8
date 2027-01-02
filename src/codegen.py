
"""
Owner: Member 4
Week 10: Machine / assembly code generation.

Converts Three-Address Code (TAC) into educational pseudo-assembly.
"""

from dataclasses import dataclass, field
from typing import Any
from xml.sax import handler


class CodeGenerationError(Exception):
    """Raised when code generation encounters an unsupported instruction."""
    pass


@dataclass
class AssemblyResult:
    """Stores generated assembly instructions."""

    instructions: list[str] = field(default_factory=list)

    def to_list(self) -> list[str]:
        return self.instructions.copy()

    def __str__(self) -> str:
        return "\n".join(self.instructions)


class CodeGenerator:
    """Converts TAC instructions into educational pseudo-assembly."""

    def __init__(self):
        self.instructions = []
        self.current_register = "R1"

    def emit(self, instruction: str):
        """Append one assembly instruction."""
        self.instructions.append(instruction)

    def translate_instruction(self, instruction):
        """Translate one TAC instruction into pseudo-assembly."""
        required_fields = ("operation", "result", "arg1", "arg2")

        if not all(hasattr(instruction, field) for field in required_fields):
            raise CodeGenerationError(
                "Invalid TAC instruction: missing required fields."
            )

        operation = instruction.operation
        handlers = {
            "declare": self.translate_declare,
            "assign": self.translate_assign,
            "binary": self.translate_binary,
            "unary": self.translate_unary,
            "label": self.translate_label,
            "goto": self.translate_goto,
            "if_false": self.translate_if_false,
            "if_true": self.translate_if_true,
            "param": self.translate_param,
            "call": self.translate_call,
            "call_void": self.translate_call_void,
            "return": self.translate_return,
            "array": self.translate_array,
            "function": self.translate_function,
            "end_function": self.translate_end_function,
            "comment": self.translate_comment,
        }

        handler = handlers.get(operation)
        if handler is None:
            raise CodeGenerationError(
                f"Unsupported TAC operation: {operation}"
            )

        handler(instruction)

    def translate_declare(self, instruction):
        self.emit(f"ALLOC {instruction.result}")

    def translate_assign(self, instruction):
        self.emit(f"LOAD {self.current_register}, {instruction.arg1}")
        self.emit(f"STORE {instruction.result}, {self.current_register}")

    def translate_label(self, instruction):
        self.emit(f"{instruction.result}:")

    def translate_goto(self, instruction):
        self.emit(f"JMP {instruction.result}")

    def translate_if_false(self, instruction):
        self.emit(f"LOAD {self.current_register}, {instruction.arg1}")
        self.emit(f"JZ {self.current_register}, {instruction.result}")

    def translate_if_true(self, instruction):
        self.emit(f"LOAD {self.current_register}, {instruction.arg1}")
        self.emit(f"JNZ {self.current_register}, {instruction.result}")

    def translate_param(self, instruction):
        self.emit(f"PUSH {instruction.arg1}")

    def translate_call(self, instruction):
        if not isinstance(instruction.arg1, str) or not instruction.arg1:
            raise CodeGenerationError(
                "Invalid function call: missing function name."
            )

        self.emit(f"CALL {instruction.arg1}, {instruction.arg2}")
        self.emit(f"STORE {instruction.result}, R0")

    def translate_call_void(self, instruction):
        if not isinstance(instruction.arg1, str) or not instruction.arg1:
            raise CodeGenerationError(
                "Invalid function call: missing function name."
            )

        self.emit(f"CALL {instruction.arg1}, {instruction.arg2}")

    def translate_return(self, instruction):
        if instruction.arg1 is not None:
            self.emit(f"LOAD R0, {instruction.arg1}")
        self.emit("RET")

    def translate_array(self, instruction):
        if not isinstance(instruction.result, str) or not instruction.result:
            raise CodeGenerationError(
                "Invalid array instruction: missing array name."
            )

        if instruction.arg1 is None:
            raise CodeGenerationError(
                "Invalid array instruction: missing array size."
            )

        self.emit(f"ALLOC_ARRAY {instruction.result}, [{instruction.arg1}]")
    
        self.emit(f"ALLOC_ARRAY {instruction.result}, [{instruction.arg1}]")

    def translate_function(self, instruction):
        self.emit(f"FUNC {instruction.result}")

    def translate_end_function(self, instruction):
        self.emit(f"END_FUNC {instruction.result}")

    def translate_comment(self, instruction):
        self.emit(f"; {instruction.arg1}")


    def translate_binary(self, instruction):
        """Translate binary arithmetic and comparison operations."""

        if (
            not isinstance(instruction.arg2, (tuple, list))
            or len(instruction.arg2) != 2
        ):
            raise CodeGenerationError(
                "Invalid binary instruction: expected an operator and right operand."
            )

        operator, right_operand = instruction.arg2

        operations = {
            "+": "ADD",
            "-": "SUB",
            "*": "MUL",
            "/": "DIV",
            ">": "GT",
            "<": "LT",
            ">=": "GTE",
            "<=": "LTE",
            "==": "EQ",
            "!=": "NE",
            "and": "AND",
            "or": "OR",
        }

        assembly_operation = operations.get(operator)

        if assembly_operation is None:
            raise CodeGenerationError(
                f"Unsupported binary operator: {operator}"
            )

        self.emit(f"LOAD {self.current_register}, {instruction.arg1}")
        self.emit(f"{assembly_operation} {self.current_register}, {right_operand}")
        self.emit(
            f"STORE {instruction.result}, {self.current_register}"
        )

    def translate_unary(self, instruction):
        """Translate unary operations."""

        operator = instruction.arg1
        operand = instruction.arg2

        if not isinstance(operator, str) or not operator:
            raise CodeGenerationError(
                "Invalid unary instruction: missing operator."
            )

        if operand is None:
            raise CodeGenerationError(
                "Invalid unary instruction: missing operand."
            )
        
        operations = {
            "-": "NEG",
            "+": "POS",
            "!": "NOT",
            "not": "NOT",
        }

        assembly_operation = operations.get(operator)

        if assembly_operation is None:
            raise CodeGenerationError(
                f"Unsupported unary operator: {operator}"
            )

        self.emit(f"LOAD {self.current_register}, {operand}")
        self.emit(f"{assembly_operation} {self.current_register}")
        self.emit(
            f"STORE {instruction.result}, {self.current_register}"
        )

    def generate(self, tac_result: Any) -> AssemblyResult:
        """Generate assembly from a TACResult or TAC instruction list."""

        self.instructions = []

        if hasattr(tac_result, "instructions"):
            source = tac_result.instructions
        elif isinstance(tac_result, list):
            source = tac_result
        else:
            raise CodeGenerationError(
                "generate() expects a TACResult or a list of TAC instructions."
            )

        for instruction in source:
            self.translate_instruction(instruction)

        return AssemblyResult(self.instructions.copy())


def generate_code(tac_result: Any) -> AssemblyResult:
    """Public helper for generating assembly from TAC."""
    return CodeGenerator().generate(tac_result)
