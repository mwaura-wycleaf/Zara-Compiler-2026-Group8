\# Technical Report – Week 3



\## 1. Introduction



This report presents the implementation of the lexical analyzer, Abstract Syntax Tree (AST), and recursive descent parser for the Zara programming language.



The objective was to convert Zara source code into tokens, recognize its grammatical structure, and represent the resulting program using an Abstract Syntax Tree.



\## 2. Lexical Analysis



The lexical analyzer was implemented in `src/lexer.py` using Python regular expressions.



It identifies:

\- Language keywords and data types.

\- Identifiers.

\- Integer and floating-point literals.

\- String and Boolean literals.

\- Arithmetic, comparison, and logical operators.

\- Punctuation and delimiters.

\- Single-line comments.



The lexer also tracks line and column positions to support error reporting.



\## 3. Abstract Syntax Tree



The AST was implemented in `src/ast\_nodes.py` using Python dataclasses.



It defines structures representing:

\- Programs and variable declarations.

\- Functions and parameters.

\- Blocks and assignments.

\- Conditional statements and loops.

\- Return statements.

\- Binary and unary expressions.

\- Literals, identifiers, arrays, and function calls.



\## 4. Recursive Descent Parser



The parser was implemented in `src/recursive\_parser.py`.



It uses recursive descent parsing and implements operator precedence through separate parsing functions for logical, equality, comparison, arithmetic, unary, and primary expressions.



The parser supports:

\- Variable declarations.

\- Function declarations and calls.

\- Assignments.

\- If-else statements.

\- For loops.

\- Do-while loops.

\- Return statements.

\- Array literals.

\- Arithmetic and logical expressions.



Syntax errors are reported through the ParserError exception, including source line and column information.



\## 5. Testing and Results



Unit tests were implemented in `tests/test\_member2.py`.



The tests cover lexical analysis, token recognition, comments, source-position tracking, invalid characters, parser functionality, operator precedence, and syntax-error handling.



Testing was performed using:



`python -m pytest -v`



\*\*Result: 20 tests passed successfully.\*\*



The sample program in `samples/week3.zara` was also parsed successfully, demonstrating support for declarations, functions, arrays, conditional statements, and loops.



\## 6. Conclusion



The Week 3 implementation successfully establishes the lexical analysis, AST representation, and recursive descent parsing components of the Zara compiler.



The lexer and parser passed all 20 automated tests. The implementation provides a foundation for subsequent compiler phases, including syntax-directed translation and intermediate code generation.

# Technical Report – Week 4

## 7. Introduction

This section presents the implementation of the bottom-up parser for the Zara programming language.

The objective was to implement an SLR(1) parser capable of recognizing valid Zara programs using LR parsing techniques.

## 8. SLR(1) Parser Implementation

The parser was implemented in `src/bottom_up_parser.py`.

It uses the SLR(1) parsing technique, which combines LR(0) item sets with FOLLOW sets to construct parsing tables.

The implementation includes:

- Grammar production definitions.
- FIRST set calculation.
- FOLLOW set calculation.
- LR(0) closure and GOTO operations.
- Canonical LR(0) item set generation.
- ACTION and GOTO parsing table construction.
- Shift and reduce operations.
- Syntax-error detection and reporting.

The parser also supports empty programs through an empty declaration list.

## 9. Supported Language Constructs

The bottom-up parser supports:

- Integer, Float, String, and Boolean declarations.
- Array declarations and array literals.
- Arithmetic expressions and operator precedence.
- Logical and comparison expressions.
- Unary expressions.
- Variable assignments.
- Function declarations and function calls.
- Function parameters and return statements.
- If-else statements.
- For loops.
- Do-while loops.
- Nested blocks.
- Empty programs and empty blocks.

The parser produces a concrete parse tree represented using `ParseNode` objects.

## 10. Testing and Results

Testing was performed using the following commands:

`python -m pytest -v`

`python compare_parsers.py`

`python test_week4_extra.py`

The results were:

| Test category | Result |
|---|---:|
| Full project test suite | 47 passed |
| Recursive and bottom-up parser comparison | 7 passed |
| Additional Week 4 tests | 14 passed |

All tests completed successfully.

The comparison tests confirmed that both parsing approaches accepted the tested valid Zara programs. Additional tests verified support for Boolean declarations, logical operators, nested function calls, empty functions, and different for-loop configurations.

Invalid syntax was also tested to verify that the parser rejects malformed expressions and declarations.

## 11. Conclusion

The Week 4 implementation successfully introduces an SLR(1) bottom-up parser into the Zara compiler project.

The parser constructs LR(0) states, generates ACTION and GOTO tables, and performs shift/reduce parsing to recognize Zara programs.

All 47 project tests, 7 parser comparison tests, and 14 additional tests passed successfully.

This implementation provides the bottom-up parsing component needed for subsequent compiler development stages.
