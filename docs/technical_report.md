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
