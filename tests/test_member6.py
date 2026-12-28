
from src.recursive_parser import parse
from src.sdt import translate, SDTError


def get_operations(instructions):
    return [instruction.operation for instruction in instructions]


def test_arithmetic_translation():
    result = translate(
        parse("Integer total = 10 + 5 * 2;")
    )

    assert result.temporary_count == 2

    operations = get_operations(result.instructions)

    assert operations == [
        "binary",
        "binary",
        "declare",
    ]

    assert result.instructions[0].attributes["operator"] == "*"
    assert result.instructions[1].attributes["operator"] == "+"


def test_variable_without_initializer():
    result = translate(
        parse("Integer age;")
    )

    instruction = result.instructions[0]

    assert instruction.operation == "declare"
    assert instruction.attributes["name"] == "age"
    assert instruction.attributes["initializer"] is None


def test_variable_assignment():
    result = translate(
        parse("Integer age = 20; age = 21;")
    )

    assert get_operations(result.instructions) == [
        "declare",
        "assign",
    ]


def test_float_expression():
    result = translate(
        parse("Float price = 10.5 + 2.5;")
    )

    binary = result.instructions[0]

    assert binary.operation == "binary"
    assert binary.attributes["data_type"] == "Float"


def test_array_translation():
    result = translate(
        parse("Array marks = [70, 80, 90];")
    )

    assert get_operations(result.instructions) == [
        "array",
        "declare",
    ]

    assert result.instructions[0].attributes["elements"] == [
        70, 80, 90
    ]


def test_function_call_translation():
    result = translate(
        parse("Integer result = calculate(10, 20);")
    )

    assert get_operations(result.instructions) == [
        "call",
        "declare",
    ]

    call = result.instructions[0]

    assert call.attributes["name"] == "calculate"
    assert call.attributes["arguments"] == [10, 20]


def test_function_declaration_translation():
    result = translate(
        parse(
            "function add(Integer a, Integer b) { "
            "return a + b; "
            "}"
        )
    )

    function = result.instructions[0]

    assert function.operation == "function"
    assert function.attributes["name"] == "add"

    assert len(function.attributes["parameters"]) == 2

    assert get_operations(
        function.attributes["body"]
    ) == ["binary", "return"]


def test_if_else_translation():
    result = translate(
        parse(
            "Boolean flag = true; "
            "if (flag) { Integer x = 10; } "
            "else { Integer x = 20; }"
        )
    )

    conditional = result.instructions[-1]

    assert conditional.operation == "if"
    assert len(conditional.attributes["then_body"]) == 1
    assert len(conditional.attributes["else_body"]) == 1


def test_for_loop_translation():
    result = translate(
        parse(
            "for (Integer i = 0; i < 10; i = i + 1) { "
            "Integer result = i * 2; "
            "}"
        )
    )

    loop = result.instructions[0]

    assert loop.operation == "for"
    assert loop.attributes["condition"] == "t1"
    assert len(loop.attributes["condition_instructions"]) == 1
    assert len(loop.attributes["body"]) >= 2
    assert len(loop.attributes["update"]) >= 1


def test_do_while_translation():
    result = translate(
        parse(
            "Integer age = 20; "
            "do { age = age + 1; } "
            "while (age < 25);"
        )
    )

    loop = result.instructions[-1]

    assert loop.operation == "do_while"
    assert len(loop.attributes["body"]) >= 1
    assert len(loop.attributes["condition_instructions"]) == 1
    assert loop.attributes["condition"] == "t2"


def test_return_translation():
    result = translate(
        parse(
            "function getAge() { return 21; }"
        )
    )

    function = result.instructions[0]

    return_instruction = function.attributes["body"][0]

    assert return_instruction.operation == "return"
    assert return_instruction.attributes["value"] == 21


def test_translation_result_to_list():
    result = translate(
        parse("Integer age = 21;")
    )

    instructions = result.to_list()

    assert isinstance(instructions, list)
    assert instructions[0]["operation"] == "declare"


def test_invalid_input():
    try:
        translate("Integer age = 21;")
        assert False, "Expected SDTError"

    except SDTError:
        pass
