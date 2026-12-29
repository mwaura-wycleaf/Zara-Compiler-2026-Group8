# Owner: Member 3
# Week 7: Three-address code generator

from dataclasses import dataclass
from typing import Any


class TACError(Exception):
    """Raised when an unsupported SDT instruction is encountered."""
    pass


@dataclass
class TACInstruction:
    """Represents one three-address code instruction."""

    operation: str
    result: Any = None
    arg1: Any = None
    arg2: Any = None

    def __str__(self):
        if self.operation == "label":
            return f"{self.result}:"
        if self.operation == "assign":
            return f"{self.result} = {self.arg1}"
        if self.operation == "binary":
            return f"{self.result} = {self.arg1} {self.arg2[0]} {self.arg2[1]}"
        if self.operation == "unary":
            return f"{self.result} = {self.arg1}{self.arg2}"
        if self.operation == "goto":
            return f"goto {self.result}"
        if self.operation == "if_false":
            return f"ifFalse {self.arg1} goto {self.result}"
        if self.operation == "if_true":
            return f"ifTrue {self.arg1} goto {self.result}"
        if self.operation == "param":
            return f"param {self.arg1}"
        if self.operation == "call":
            return f"{self.result} = call {self.arg1}, {self.arg2}"
        if self.operation == "call_void":
            return f"call {self.arg1}, {self.arg2}"
        if self.operation == "return":
            return "return" if self.arg1 is None else f"return {self.arg1}"
        if self.operation == "declare":
            return f"declare {self.result}"
        if self.operation == "array":
            return f"{self.result} = array [{self.arg1}]"
        if self.operation == "function":
            return f"function {self.result}:"
        if self.operation == "end_function":
            return f"end function {self.result}"
        if self.operation == "comment":
            return f"# {self.arg1}"

        raise TACError(f"Cannot format TAC operation: {self.operation}")


@dataclass
class TACResult:
    """Contains generated TAC instructions."""

    instructions: list[TACInstruction]
    temporary_count: int
    label_count: int

    def to_list(self):
        return [str(instruction) for instruction in self.instructions]

    def __str__(self):
        return "\n".join(self.to_list())


class TACGenerator:
    """Converts Week 6 SDT instructions into linear TAC."""

    def __init__(self):
        self.instructions = []
        self.temp_count = 0
        self.label_count = 0

    def emit(self, operation, result=None, arg1=None, arg2=None):
        instruction = TACInstruction(operation, result, arg1, arg2)
        self.instructions.append(instruction)
        return instruction

    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def track_temp(self, value):
        if (
            isinstance(value, str)
            and value.startswith("t")
            and value[1:].isdigit()
        ):
            self.temp_count = max(self.temp_count, int(value[1:]))

    def new_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def emit_label(self, label):
        self.emit("label", result=label)

    def generate(self, translation_result):
        self.instructions = []
        self.temp_count = 0
        self.label_count = 0

        if hasattr(translation_result, "instructions"):
            source_instructions = translation_result.instructions
        elif isinstance(translation_result, list):
            source_instructions = translation_result
        else:
            raise TACError(
                "generate() expects a TranslationResult or a list of SDT instructions."
            )

        self.translate_instructions(source_instructions)

        return TACResult(
            instructions=self.instructions,
            temporary_count=self.temp_count,
            label_count=self.label_count,
        )

    def translate_instructions(self, instructions):
        for instruction in instructions:
            self.translate_instruction(instruction)

    def translate_instruction(self, instruction):
        operation = instruction.operation
        attributes = instruction.attributes

        handlers = {
            "binary": self.translate_binary,
            "unary": self.translate_unary,
            "declare": self.translate_declaration,
            "assign": self.translate_assignment,
            "array": self.translate_array,
            "call": self.translate_call,
            "function": self.translate_function,
            "if": self.translate_if,
            "for": self.translate_for,
            "do_while": self.translate_do_while,
        }

        if operation in handlers:
            handlers[operation](attributes)
        elif operation == "expression":
            pass
        elif operation == "return":
            self.emit("return", arg1=attributes.get("value"))
        else:
            raise TACError(f"Unsupported SDT operation: {operation}")

    def translate_binary(self, attributes):
        self.track_temp(attributes["result"])
        self.emit(
            "binary",
            result=attributes["result"],
            arg1=attributes["left"],
            arg2=(attributes["operator"], attributes["right"]),
        )

    def translate_unary(self, attributes):
        self.track_temp(attributes["result"])
        self.emit(
            "unary",
            result=attributes["result"],
            arg1=attributes["operator"],
            arg2=attributes["operand"],
        )

    def translate_declaration(self, attributes):
        name = attributes["name"]
        initializer = attributes.get("initializer")
        self.emit("declare", result=name)

        if initializer is not None:
            self.emit("assign", result=name, arg1=initializer)

    def translate_assignment(self, attributes):
        self.emit(
            "assign",
            result=attributes["name"],
            arg1=attributes["value"],
        )

    def translate_array(self, attributes):
        self.track_temp(attributes["result"])
        elements = ", ".join(str(value) for value in attributes["elements"])
        self.emit("array", result=attributes["result"], arg1=elements)

    def translate_call(self, attributes):
        name = attributes["name"]
        arguments = attributes.get("arguments", [])
        result = attributes.get("result")

        if result is not None:
            self.track_temp(result)

        for argument in arguments:
            self.emit("param", arg1=argument)

        if result is None:
            self.emit("call_void", arg1=name, arg2=len(arguments))
        else:
            self.emit("call", result=result, arg1=name, arg2=len(arguments))

    def translate_function(self, attributes):
        name = attributes["name"]
        parameters = attributes.get("parameters", [])
        body = attributes.get("body", [])

        self.emit("function", result=name)

        for parameter in parameters:
            self.emit("comment", arg1=f"Parameter: {parameter['name']}")

        self.translate_instructions(body)
        self.emit("end_function", result=name)

    def translate_if(self, attributes):
        condition = attributes["condition"]
        then_body = attributes.get("then_body", [])
        else_body = attributes.get("else_body", [])

        else_label = self.new_label()
        end_label = self.new_label()

        self.emit("if_false", result=else_label, arg1=condition)
        self.translate_instructions(then_body)

        if else_body:
            self.emit("goto", result=end_label)

        self.emit_label(else_label)

        if else_body:
            self.translate_instructions(else_body)

        self.emit_label(end_label)

    def translate_for(self, attributes):
        initializer = attributes.get("initializer", [])
        condition_instructions = attributes.get("condition_instructions", [])
        condition = attributes.get("condition")
        update = attributes.get("update", [])
        body = attributes.get("body", [])

        start_label = self.new_label()
        end_label = self.new_label()

        self.translate_instructions(initializer)
        self.emit_label(start_label)
        self.translate_instructions(condition_instructions)

        if condition is not None:
            self.emit("if_false", result=end_label, arg1=condition)

        self.translate_instructions(body)
        self.translate_instructions(update)
        self.emit("goto", result=start_label)
        self.emit_label(end_label)

    def translate_do_while(self, attributes):
        body = attributes.get("body", [])
        condition_instructions = attributes.get("condition_instructions", [])
        condition = attributes.get("condition")

        start_label = self.new_label()
        end_label = self.new_label()

        self.emit_label(start_label)
        self.translate_instructions(body)
        self.translate_instructions(condition_instructions)

        if condition is not None:
            self.emit("if_false", result=end_label, arg1=condition)

        self.emit("goto", result=start_label)
        self.emit_label(end_label)


def generate(translation_result):
    """Generate TAC from a Week 6 translation result."""
    return TACGenerator().generate(translation_result)
