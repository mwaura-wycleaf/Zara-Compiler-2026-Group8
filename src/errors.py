
"""Centralized error reporting and recovery for the Zara compiler."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class CompilerError:
    """Represents one compiler diagnostic."""

    category: str
    message: str
    line: int = 0
    column: int = 0

    def __str__(self):
        location = f"line {self.line}"
        if self.column:
            location += f", column {self.column}"

        return f"{self.category} error at {location}: {self.message}"


class ErrorHandler:
    """Collects, tracks and formats compiler errors."""

    VALID_CATEGORIES = {
        "Lexical",
        "Syntax",
        "Semantic",
        "Runtime",
    }

    def __init__(self, max_errors: int = 100):
        if not isinstance(max_errors, int) or isinstance(max_errors, bool):
            raise TypeError("max_errors must be an integer")
        if max_errors < 1:
            raise ValueError("max_errors must be at least 1")

        self.errors: list[CompilerError] = []
        self.max_errors = max_errors

    def report(
        self,
        category: str,
        message: str,
        line: int = 0,
        column: int = 0,
    ) -> Optional[CompilerError]:
        if category not in self.VALID_CATEGORIES:
            raise ValueError(f"Invalid error category: {category}")

        if len(self.errors) >= self.max_errors:
            return None

        error = CompilerError(category, message, line, column)
        self.errors.append(error)
        return error

    def add(self, error: CompilerError) -> None:
        if not isinstance(error, CompilerError):
            raise TypeError("Expected a CompilerError instance")

        if len(self.errors) < self.max_errors:
            self.errors.append(error)

    def extend(self, errors: list[CompilerError]) -> None:
        for error in errors:
            self.add(error)
            if len(self.errors) >= self.max_errors:
                break

    def has_errors(self) -> bool:
        return bool(self.errors)

    def should_continue(self) -> bool:
        """Return False when the error limit has been reached."""
        return len(self.errors) < self.max_errors

    def get_errors(self) -> list[CompilerError]:
        return self.errors.copy()

    def checkpoint(self) -> int:
        """Record the current error count."""
        return len(self.errors)

    def errors_since(self, checkpoint: int) -> list[CompilerError]:
        """Return errors reported after a checkpoint."""
        if not isinstance(checkpoint, int) or isinstance(checkpoint, bool):
            raise TypeError("checkpoint must be an integer")
        if not 0 <= checkpoint <= len(self.errors):
            raise ValueError("Invalid checkpoint")

        return self.errors[checkpoint:].copy()

    def clear(self) -> None:
        self.errors.clear()

    def format_errors(self) -> str:
        return "\n".join(str(error) for error in self.errors)

    def count(self, category: Optional[str] = None) -> int:
        if category is None:
            return len(self.errors)

        return sum(
            error.category == category
            for error in self.errors
        )
