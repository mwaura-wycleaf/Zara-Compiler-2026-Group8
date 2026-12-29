
import pytest

from src.main import compile_source
from src.tac_generator import TACResult
from src.recursive_parser import ParserError
from src.semantic_analyzer import SemanticError


def test_compile_valid_program():
    source = """
    Integer age = 21;
    Integer year = 2026;
    Integer result = age + year;
    """

    result = compile_source(source)

    assert isinstance(result, TACResult)

    code = result.to_list()

    assert "declare age" in code
    assert "age = 21" in code
    assert "declare year" in code
    assert "year = 2026" in code
    assert "t1 = age + year" in code
    assert "result = t1" in code


def test_compile_semantic_error():
    source = """
    Integer age = 21;
    age = "hello";
    """

    with pytest.raises(SemanticError):
        compile_source(source)


def test_compile_syntax_error():
    source = """
    Integer age = 21
    """

    with pytest.raises(ParserError):
        compile_source(source)
