from src.bottom_up_parser import parse
from src.parse_tree_to_ast import convert_parse_tree
from src.ast_nodes import (
    Program,
    VariableDeclaration,
    FunctionDeclaration,
    IfStatement,
    ForStatement,
    DoWhileStatement,
    ArrayLiteral,
    BinaryExpression,
)
from src.semantic_analyzer import analyze
from src.sdt import translate
from src.tac_generator import generate


def convert(source):
    """Parse Zara source and convert its parse tree into the shared AST."""
    return convert_parse_tree(parse(source))


def test_basic_variable_declarations():
    source = """
    Integer age = 21;
    Float price = 99.5;
    String name = "Elisha";
    Boolean active = true;
    """

    ast = convert(source)

    assert isinstance(ast, Program)
    assert len(ast.declarations) == 4
    assert all(
        isinstance(item, VariableDeclaration)
        for item in ast.declarations
    )


def test_expression_precedence_and_parentheses():
    ast = convert("Integer total = (10 + 5) * 2;")

    expression = ast.declarations[0].initializer

    assert isinstance(expression, BinaryExpression)
    assert expression.operator == "*"
    assert isinstance(expression.left, BinaryExpression)
    assert expression.left.operator == "+"


def test_array_conversion():
    ast = convert("Array marks = [70, 80, 90];")

    initializer = ast.declarations[0].initializer

    assert isinstance(initializer, ArrayLiteral)
    assert len(initializer.elements) == 3


def test_function_conversion():
    source = """
    function calculate(Integer a, Integer b) {
        Integer result = a + b;
        return result;
    }
    """

    ast = convert(source)
    function = ast.declarations[0]

    assert isinstance(function, FunctionDeclaration)
    assert function.name == "calculate"
    assert len(function.parameters) == 2


def test_control_flow_conversion():
    source = """
    Integer count = 0;

    if (count < 10) {
        count = count + 1;
    } else {
        count = 0;
    }

    for (Integer i = 0; i < 5; i = i + 1) {
        count = count + i;
    }

    do {
        count = count + 1;
    } while (count < 20);
    """

    ast = convert(source)

    assert isinstance(ast.declarations[1], IfStatement)
    assert isinstance(ast.declarations[2], ForStatement)
    assert isinstance(ast.declarations[3], DoWhileStatement)


def test_full_compiler_pipeline():
    source = """
    Integer total = (10 + 5) * 2;
    Array marks = [70, 80, 90];

    function calculate(Integer a, Integer b) {
        Integer result = a + b;
        return result;
    }

    Integer count = 0;

    if (count < 10) {
        count = count + 1;
    } else {
        count = 0;
    }

    for (Integer i = 0; i < 5; i = i + 1) {
        count = count + i;
    }

    do {
        count = count + 1;
    } while (count < 20);
    """

    tree = parse(source)
    ast = convert_parse_tree(tree)

    assert isinstance(ast, Program)
    assert len(ast.declarations) == 7

    assert analyze(ast) is True

    sdt_result = translate(ast)
    assert len(sdt_result.instructions) > 0

    tac_result = generate(sdt_result)
    tac_code = str(tac_result)

    assert "function calculate:" in tac_code
    assert "array [70, 80, 90]" in tac_code
    assert "ifFalse" in tac_code
    assert "goto" in tac_code
