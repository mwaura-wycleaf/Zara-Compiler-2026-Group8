import pytest

from src.errors import CompilerError, ErrorHandler

def test_report_error():
    handler = ErrorHandler()
    error = handler.report("Lexical", "Illegal character", 2, 5)

    assert isinstance(error, CompilerError)
    assert handler.has_errors()

def test_error_location_and_formatting():
    handler = ErrorHandler()
    handler.report("Syntax", "Missing semicolon", 3, 8)

    assert handler.format_errors() == (
        "Syntax error at line 3, column 8: Missing semicolon"
    )

def test_collect_multiple_errors():
    handler = ErrorHandler()

    handler.report("Lexical", "Invalid character", 1, 2)
    handler.report("Syntax", "Missing semicolon", 2, 5)
    handler.report("Semantic", "Undeclared variable", 3, 1)

    assert handler.count() == 3

def test_count_by_category():
    handler = ErrorHandler()

    handler.report("Syntax", "Missing semicolon", 1)
    handler.report("Syntax", "Unexpected token", 2)
    handler.report("Semantic", "Type mismatch", 3)

    assert handler.count("Syntax") == 2
    assert handler.count("Semantic") == 1
    assert handler.count("Runtime") == 0

def test_add_existing_error():
    handler = ErrorHandler()
    error = CompilerError("Semantic", "Type mismatch", 4, 2)

    handler.add(error)

    assert handler.get_errors() == [error]

def test_extend_errors():
    handler = ErrorHandler()
    errors = [
        CompilerError("Lexical", "Invalid character", 1, 1),
        CompilerError("Syntax", "Missing bracket", 2, 3),
    ]

    handler.extend(errors)

    assert handler.count() == 2

def test_clear_errors():
    handler = ErrorHandler()
    handler.report("Syntax", "Unexpected token", 1)

    handler.clear()

    assert not handler.has_errors()
    assert handler.count() == 0

def test_invalid_category():
    handler = ErrorHandler()

    with pytest.raises(ValueError):
        handler.report("Unknown", "Some error", 1)

def test_add_invalid_object():
    handler = ErrorHandler()

    with pytest.raises(TypeError):
        handler.add("Not an error")

def test_get_errors_returns_copy():
    handler = ErrorHandler()
    handler.report("Syntax", "Missing semicolon", 1)

    errors = handler.get_errors()
    errors.clear()

    assert handler.count() == 1

def test_error_limit():
    handler = ErrorHandler(max_errors=2)
    handler.report("Syntax", "Error one", 1)
    handler.report("Syntax", "Error two", 2)
    result = handler.report("Syntax", "Error three", 3)

    assert handler.count() == 2
    assert result is None

def test_should_continue():
    handler = ErrorHandler(max_errors=2)

    assert handler.should_continue()
    handler.report("Syntax", "Error one", 1)
    assert handler.should_continue()
    handler.report("Syntax", "Error two", 2)

    assert not handler.should_continue()

def test_checkpoint_and_errors_since():
    handler = ErrorHandler()
    handler.report("Lexical", "Invalid character", 1)

    checkpoint = handler.checkpoint()

    handler.report("Syntax", "Missing semicolon", 2)
    handler.report("Semantic", "Undeclared variable", 3)

    new_errors = handler.errors_since(checkpoint)

    assert len(new_errors) == 2
    assert new_errors[0].category == "Syntax"
    assert new_errors[1].category == "Semantic"

def test_invalid_max_errors():
    with pytest.raises(ValueError):
        ErrorHandler(max_errors=0)

def test_invalid_checkpoint():
    handler = ErrorHandler()

    with pytest.raises(ValueError):
        handler.errors_since(1)
