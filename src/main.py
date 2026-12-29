
# Owner: Member 1
# Main entry point for the Zara Compiler

from src.recursive_parser import parse
from src.semantic_analyzer import analyze
from src.sdt import translate
from src.tac_generator import generate


def compile_source(source_code):
    """
    Compile Zara source code through all currently implemented phases.

    Returns:
        TACResult: Generated three-address code.
    """

    # Phase 1: Parsing
    program = parse(source_code)

    # Phase 2: Semantic Analysis
    analyze(program)

    # Phase 3: Syntax-Directed Translation
    translation_result = translate(program)

    # Phase 4: Three-Address Code Generation
    tac_result = generate(translation_result)

    return tac_result


def main():
    source_code = """
    Integer age = 21;
    Integer year = 2026;
    Integer result = age + year;
    """

    try:
        tac_result = compile_source(source_code)

        print("Compilation successful!")
        print("\nGenerated Three-Address Code:")
        print(tac_result)

    except Exception as error:
        print(f"Compilation failed: {error}")


if __name__ == "__main__":
    main()
