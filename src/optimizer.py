
"""Week 8 optimization framework for Zara three-address code (TAC)."""

from typing import Any
import operator


class OptimizationError(ValueError):
    """Raised when the supplied TAC input is not in a supported format."""


class Optimizer:
    """Apply optimization passes to a TAC instruction sequence."""

    def optimize(self, tac_result: Any) -> Any:
        """Return an optimized copy without modifying the original input."""
        instructions, is_result = self._get_instructions(tac_result)
        optimized = self._run_passes(instructions)

        if not is_result:
            return optimized

        try:
            return type(tac_result)(
                instructions=optimized,
                temporary_count=tac_result.temporary_count,
                label_count=tac_result.label_count,
            )
        except (AttributeError, TypeError) as exc:
            raise OptimizationError(
                "TAC result must expose instructions, temporary_count, "
                "and label_count, and support reconstruction with those fields."
            ) from exc

    @staticmethod
    def _get_instructions(tac_result: Any) -> tuple[list, bool]:
        """Validate and copy the instruction sequence."""
        if isinstance(tac_result, list):
            instructions = tac_result
            is_result = False
        else:
            instructions = getattr(tac_result, "instructions", None)
            is_result = True

        if not isinstance(instructions, list):
            raise OptimizationError(
                "Expected a list of TAC instructions or a TACResult "
                "containing an instructions list."
            )

        for index, instruction in enumerate(instructions):
            if not hasattr(instruction, "operation"):
                raise OptimizationError(
                    f"TAC instruction at index {index} has no operation field."
                )

        return list(instructions), is_result

    @staticmethod
    def _constant_folding(instructions: list) -> list:
        """Evaluate operations with constant operands."""

        binary_operators = {
            "+": operator.add,
            "-": operator.sub,
            "*": operator.mul,
            "/": operator.truediv,
            "%": operator.mod,
            "**": operator.pow,
            "==": operator.eq,
            "!=": operator.ne,
            "<": operator.lt,
            "<=": operator.le,
            ">": operator.gt,
            ">=": operator.ge,
            "and": lambda a, b: a and b,
            "or": lambda a, b: a or b,
        }

        unary_operators = {
            "-": operator.neg,
            "+": operator.pos,
            "!": operator.not_,
        }

        constants = {}
        optimized = []

        for instruction in instructions:
            operation = instruction.operation
            result = instruction.result

            # Prevent constant values from being propagated across control-flow boundaries.
            if operation in {
                "label",
                "goto",
                "if_false",
                "if_true",
                "return",
                "function",
                "end_function",
            }:
                constants.clear()

            if operation == "assign":
                value = instruction.arg1

                if isinstance(value, (int, float, bool)):
                    constants[result] = value
                else:
                    constants.pop(result, None)

                optimized.append(instruction)
                continue

            if operation == "binary":
                operator_symbol, right = instruction.arg2
                left = instruction.arg1

                left = constants.get(left, left)
                right = constants.get(right, right)

                if (
                    isinstance(left, (int, float, bool))
                    and isinstance(right, (int, float, bool))
                    and operator_symbol in binary_operators
                ):
                    try:
                        value = binary_operators[operator_symbol](left, right)
                        instruction = type(instruction)(
                            "assign",
                            result=result,
                            arg1=value,
                        )
                        constants[result] = value
                    except (ArithmeticError, TypeError, ValueError):
                        constants.pop(result, None)
                else:
                    constants.pop(result, None)

            elif operation == "unary":
                operator_symbol = instruction.arg1
                operand = constants.get(instruction.arg2, instruction.arg2)

                if (
                    isinstance(operand, (int, float, bool))
                    and operator_symbol in unary_operators
                ):
                    try:
                        value = unary_operators[operator_symbol](operand)
                        instruction = type(instruction)(
                            "assign",
                            result=result,
                            arg1=value,
                        )
                        constants[result] = value
                    except (ArithmeticError, TypeError, ValueError):
                        constants.pop(result, None)
                else:
                    constants.pop(result, None)

            optimized.append(instruction)

        return optimized

    @staticmethod
    def _remove_redundant_assignments(instructions: list) -> list:
        """Remove assignments overwritten before being read in straight-line code."""

        pending = {}
        removed = set()
        pure_operations = {"assign", "binary", "unary"}

        def is_temporary(value):
            return (
                isinstance(value, str)
                and value.startswith("t")
                and value[1:].isdigit()
            )

        for index, instruction in enumerate(instructions):
            operation = instruction.operation
            result = instruction.result

            if operation == "assign":
                operands = [instruction.arg1]
            elif operation == "binary":
                operands = [instruction.arg1, instruction.arg2[1]]
            elif operation == "unary":
                operands = [instruction.arg2]
            else:
                operands = [instruction.arg1, instruction.arg2]

            # A read makes the pending assignment necessary.
            for operand in operands:
                if isinstance(operand, str):
                    pending.pop(operand, None)

            if (
                operation == "assign"
                and isinstance(result, str)
                and not is_temporary(result)
            ):
                previous = pending.get(result)

                if previous is not None:
                    removed.add(previous)

                pending[result] = index

            elif operation not in pure_operations:
                # Do not optimize across control flow or side effects.
                pending.clear()

            elif (
                operation in {"binary", "unary"}
                and isinstance(result, str)
            ):
                pending.pop(result, None)

        return [
            instruction
            for index, instruction in enumerate(instructions)
            if index not in removed
        ]

    @staticmethod
    def _dead_code_elimination(instructions: list) -> list:
        """Remove unused temporary assignments and pure computations."""

        instructions = Optimizer._remove_redundant_assignments(instructions)
        live_variables = set()
        optimized = []

        pure_operations = {"assign", "binary", "unary"}

        def is_temporary(value):
            return (
                isinstance(value, str)
                and value.startswith("t")
                and value[1:].isdigit()
            )

        for instruction in reversed(instructions):
            operation = instruction.operation
            result = instruction.result

            if operation in pure_operations:

                # Always preserve assignments to program variables.
                if not is_temporary(result):
                    if result is not None:
                        live_variables.discard(result)

                    if operation == "assign":
                        operands = [instruction.arg1]

                    elif operation == "binary":
                        operands = [
                            instruction.arg1,
                            instruction.arg2[1],
                        ]

                    else:
                        operands = [instruction.arg2]

                    for operand in operands:
                        if isinstance(operand, str):
                            live_variables.add(operand)

                    optimized.append(instruction)
                    continue

                # Remove unused temporary calculations.
                if result not in live_variables:
                    continue

                live_variables.discard(result)

                if operation == "assign":
                    operands = [instruction.arg1]

                elif operation == "binary":
                    operands = [
                        instruction.arg1,
                        instruction.arg2[1],
                    ]

                else:
                    operands = [instruction.arg2]

                for operand in operands:
                    if isinstance(operand, str):
                        live_variables.add(operand)

            else:
                # Preserve control flow and possible side effects.
                for operand in (instruction.arg1, instruction.arg2):
                    if isinstance(operand, str):
                        live_variables.add(operand)

            optimized.append(instruction)

        return list(reversed(optimized))

    @staticmethod
    def _find_loops(instructions: list) -> list:
        """Find loops using backward goto instructions."""
        label_positions = {}

        for index, instruction in enumerate(instructions):
            if instruction.operation == "label":
                label_positions[instruction.result] = index

        loops = []

        for end_index, instruction in enumerate(instructions):
            if instruction.operation != "goto":
                continue

            start_index = label_positions.get(instruction.result)

            if start_index is not None and start_index < end_index:
                loops.append((start_index, end_index))

        # Process inner loops before outer loops.
        loops.sort(key=lambda loop: loop[1] - loop[0])

        return loops

    @staticmethod
    def _loop_invariants(instructions: list, start: int, end: int) -> list:
        """Identify safe, loop-invariant binary and unary computations."""

        loop_instructions = instructions[start + 1:end]

        modified_variables = set()

        # Identify variables assigned inside the loop.
        for instruction in loop_instructions:
            if instruction.operation in {"assign", "binary", "unary"}:
                if instruction.result is not None:
                    modified_variables.add(instruction.result)

        invariant_variables = set()
        invariant_instructions = []

        safe_binary_operators = {
            "+", "-", "*", "==", "!=", "<", "<=", ">", ">="
        }

        safe_unary_operators = {"-", "+", "!"}

        for instruction in loop_instructions:
            if instruction.operation == "binary":
                operator_symbol, right = instruction.arg2
                left = instruction.arg1

                if operator_symbol not in safe_binary_operators:
                    continue

                operands = [left, right]

            elif instruction.operation == "unary":
                operator_symbol = instruction.arg1
                operand = instruction.arg2

                if operator_symbol not in safe_unary_operators:
                    continue

                operands = [operand]

            else:
                continue

            # A value is invariant if it is not modified in the loop,
            # or it was produced by an earlier invariant calculation.
            if all(
                not isinstance(value, str)
                or value not in modified_variables
                or value in invariant_variables
                for value in operands
            ):
                invariant_variables.add(instruction.result)
                invariant_instructions.append(instruction)

        return invariant_instructions

    @staticmethod
    def _loop_invariant_code_motion(instructions: list) -> list:
        """Move safe loop-invariant calculations before their loops."""

        optimized = list(instructions)

        while True:
            loops = Optimizer._find_loops(optimized)
            moved = False

            for start, end in loops:
                invariants = Optimizer._loop_invariants(
                    optimized, start, end
                )

                if not invariants:
                    continue

                invariant_ids = {id(instruction) for instruction in invariants}

                # Keep invariant calculations in their original order.
                hoisted = [
                    instruction
                    for instruction in optimized[start + 1:end]
                    if id(instruction) in invariant_ids
                ]

                remaining = [
                    instruction
                    for instruction in optimized[start + 1:end]
                    if id(instruction) not in invariant_ids
                ]

                # Place invariant calculations immediately before the loop.
                optimized = (
                    optimized[:start]
                    + hoisted
                    + [optimized[start]]
                    + remaining
                    + [optimized[end]]
                    + optimized[end + 1:]
                )

                moved = True
                break

            if not moved:
                break

        return optimized

    @staticmethod
    def _run_passes(instructions: list) -> list:
        """Run all available optimization passes."""

        optimized = Optimizer._loop_invariant_code_motion(instructions)
        optimized = Optimizer._constant_folding(optimized)
        optimized = Optimizer._dead_code_elimination(optimized)

        return optimized

def optimize(tac_result: Any) -> Any:
    """Convenience function for optimizing TAC."""
    return Optimizer().optimize(tac_result)