from src.recursive_parser import parse
from src.sdt import translate
from src.tac_generator import generate, TACError


def compile_to_tac(source):
    ast = parse(source)
    sdt_result = translate(ast)
    return generate(sdt_result)


def test_arithmetic_tac():
    result = compile_to_tac(
        "Integer total = 10 + 5 * 2;"
    )

    code = result.to_list()

    assert "t1 = 5 * 2" in code
    assert "t2 = 10 + t1" in code
    assert "declare total" in code
    assert "total = t2" in code
    assert result.temporary_count == 2


def test_variable_without_initializer():
    result = compile_to_tac("Integer age;")

    assert result.to_list() == [
        "declare age"
    ]


def test_variable_assignment():
    result = compile_to_tac(
        "Integer age = 20; age = 21;"
    )

    code = result.to_list()

    assert "declare age" in code
    assert "age = 20" in code
    assert "age = 21" in code


def test_float_expression():
    result = compile_to_tac(
        "Float price = 10.5 + 2.5;"
    )

    assert "t1 = 10.5 + 2.5" in result.to_list()


def test_unary_expression():
    result = compile_to_tac(
        "Boolean active = !false;"
    )

    assert "t1 = !False" in result.to_list()


def test_array_translation():
    result = compile_to_tac(
        "Array marks = [70, 80, 90];"
    )

    code = result.to_list()

    assert "t1 = array [70, 80, 90]" in code
    assert "marks = t1" in code


def test_function_call():
    result = compile_to_tac(
        "Integer answer = calculate(10, 20);"
    )

    code = result.to_list()

    assert "param 10" in code
    assert "param 20" in code
    assert "t1 = call calculate, 2" in code
    assert "answer = t1" in code


def test_function_declaration():
    result = compile_to_tac(
        "function add(Integer a, Integer b) { "
        "return a + b; "
        "}"
    )

    code = result.to_list()

    assert "function add:" in code
    assert "# Parameter: a" in code
    assert "# Parameter: b" in code
    assert "t1 = a + b" in code
    assert "return t1" in code
    assert "end function add" in code


def test_if_else():
    result = compile_to_tac(
        "Boolean flag = true; "
        "if (flag) { Integer x = 10; } "
        "else { Integer x = 20; }"
    )

    code = result.to_list()

    assert any(
        instruction.startswith("ifFalse flag goto")
        for instruction in code
    )

    assert "x = 10" in code
    assert "x = 20" in code

    assert result.label_count == 2


def test_for_loop():
    result = compile_to_tac(
        "for (Integer i = 0; i < 10; i = i + 1) { "
        "Integer result = i * 2; "
        "}"
    )

    code = result.to_list()

    assert "declare i" in code
    assert "i = 0" in code

    assert any(
        instruction.startswith("ifFalse t")
        for instruction in code
    )

    assert "goto L1" in code
    assert "declare result" in code


def test_do_while_loop():
    result = compile_to_tac(
        "Integer age = 20; "
        "do { age = age + 1; } "
        "while (age < 25);"
    )

    code = result.to_list()

    assert "age = 20" in code
    assert "t1 = age + 1" in code
    assert "age = t1" in code

    assert "goto L1" in code

    assert any(
        instruction.startswith("ifFalse t")
        for instruction in code
    )


def test_return_statement():
    result = compile_to_tac(
        "function getAge() { return 21; }"
    )

    assert "return 21" in result.to_list()


def test_translation_result():
    result = compile_to_tac(
        "Integer age = 21;"
    )

    assert result.instructions
    assert isinstance(result.to_list(), list)
    assert str(result) == "\n".join(result.to_list())


def test_invalid_input():
    try:
        generate("Integer age = 21;")
        assert False, "Expected TACError"
    except TACError:
        pass