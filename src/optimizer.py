
"""Week 8 optimization framework for Zara three-address code (TAC)."""

from typing import Any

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
    def _run_passes(instructions: list) -> list:
        """Optimization pipeline; optimization passes will be added here."""
        return instructions

def optimize(tac_result: Any) -> Any:
    """Convenience function for optimizing TAC."""
    return Optimizer().optimize(tac_result)