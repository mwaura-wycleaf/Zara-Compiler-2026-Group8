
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
    def _dead_code_elimination(instructions: list) -> list:
        """Remove unused assignments and other pure computations."""

        live_variables = set()
        optimized = []

        pure_operations = {"assign", "binary", "unary"}

        for instruction in reversed(instructions):
            operation = instruction.operation
            result = instruction.result

            if operation in pure_operations:
                if result is not None and result not in live_variables:
                    continue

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

            else:
                # Preserve unknown operations and possible side effects.
                for operand in (instruction.arg1, instruction.arg2):
                    if isinstance(operand, str):
                        live_variables.add(operand)

            optimized.append(instruction)

        return list(reversed(optimized))


    @staticmethod
    def _run_passes(instructions: list) -> list:
        """Run the available optimization passes."""
        optimized = Optimizer._constant_folding(instructions)
        optimized = Optimizer._dead_code_elimination(optimized)
        return optimized


def optimize(tac_result: Any) -> Any:
    """Convenience function for optimizing TAC."""
    return Optimizer().optimize(tac_result)
