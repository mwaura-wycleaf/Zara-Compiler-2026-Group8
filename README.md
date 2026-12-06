# Zara Compiler: Group 8 (2026)

Course: CCS 3207 Compiler Construction
Project: Compiler for the Zara programming language

## Group Members

| #   | Name                    | Reg. No.          | Role         | Responsibilities                                                              |
| --- | ----------------------- | ----------------- | ------------ | ----------------------------------------------------------------------------- |
| 1   | Wycliff Ng'ang'a Mwaura | C026-01-0745/2024 | Group Leader | Symbol table, semantic analysis, error handling, repo admin, technical report |
| 2   | Masaku John Wambua      | C026-01-0775/2024 | Member       | Lexer, recursive descent parser, OO features                                  |
| 3   | Elisha Muthomi Kirianki | C026-01-0789/2024 | Member       | Bottom-up parser, syntax-directed translation, three-address code             |
| 4   | Chris Muchemi Mwangi    | C026-01-0779/2024 | Member       | Optimization, machine code generation, video, contribution report             |

## Supported Zara Features

- Types: Integer, Float, String, Array, Stack
- Operators: =, *, /, -, >, ==
- Control: if-else, do-while, for
- Functions, methods, classes, objects, inheritance

## Zara Language Syntax

Zara uses explicit type declarations. Every variable must declare its data type before its name.

### Variable Declarations

```zara
Integer age = 21;
Float price = 99.5;
String name = "Wycliff";
Array marks = [70, 80, 90];
Stack history = [];
```

### Functions

Functions are declared using the `function` keyword. Parameters are enclosed in parentheses, while the function body is enclosed in curly braces.

```zara
function greet(String name) {
    String message = "Hello";
}
```

### Syntax Conventions

- Explicit type declarations are required.
- Statements end with a semicolon (`;`).
- Code blocks use curly braces (`{ }`).
- Functions begin with the `function` keyword.

**Note:** This is the initial Zara syntax specification. It may be refined as lexer and parser development progresses. The formal grammar is maintained in `docs/grammar.md`.

## What Each File Does

### src/ (compiler code)

| File                   | Owner    | Week | Purpose                                                        |
| ---------------------- | -------- | ---- | -------------------------------------------------------------- |
| `main.py`              | Member 1 | all  | Runs all compiler phases on a .zara file                       |
| `symbol_table.py`      | Member 1 | 1    | Stores identifiers (add, update, search, retrieve)             |
| `lexer.py`             | Member 2 | 2    | Breaks source code into tokens using regex                     |
| `recursive_parser.py`  | Member 2 | 3    | Recursive descent parser                                       |
| `ast_nodes.py`         | Member 2 | 3    | Syntax tree node classes used by several phases                |
| `bottom_up_parser.py`  | Member 3 | 4    | Shift-reduce / LR parser                                       |
| `semantic_analyzer.py` | Member 1 | 5    | Type checking and scope checking                               |
| `sdt.py`               | Member 3 | 6    | Syntax-directed translation                                    |
| `tac_generator.py`     | Member 3 | 7    | Generates three-address code                                   |
| `optimizer.py`         | Member 4 | 8    | Constant folding, dead code elimination, loop-invariant motion |
| `oop.py`               | Member 2 | 9    | Classes, objects and inheritance support                       |
| `codegen.py`           | Member 4 | 10   | Generates assembly / machine code                              |
| `errors.py`            | Member 1 | 11   | Error reporting and recovery                                   |

### tests/

| File                                   | Purpose                            |
| -------------------------------------- | ---------------------------------- |
| `test_member1.py` to `test_member4.py` | Tests for each member's own phases |

### docs/

| File                  | Purpose                                                           |
| --------------------- | ----------------------------------------------------------------- |
| `grammar.md`          | The Zara grammar the group agreed on                              |
| `technical_report.md` | Technical report (each member writes their own section)           |
| `contributions.md`    | Running log of who did what                                       |
| `progress/`           | One weekly progress update per week (week-01.md, week-02.md, ...) |

### samples/

| File         | Purpose                                                              |
| ------------ | -------------------------------------------------------------------- |
| `week1.zara` | Sample Zara program for the symbol table demo (more added each week) |

### Other

| File         | Purpose                                                  |
| ------------ | -------------------------------------------------------- |
| `README.md`  | This file                                                |
| `.gitignore` | Stops Python cache and editor files from being committed |

## Setup

1. Install Python 3.11 or newer and Git.
2. Clone the repo: git clone <repo-url> then cd Zara-Compiler-2026-Group8
3. Install tools: pip install pytestq

## How to Run

- Compile a Zara program: python src/main.py samples/week1.zara
- Run all tests: pytest tests/

## Team Workflow (read before you commit)

1. _Never commit straight to main._ Create your own branch, for example feature/week2-lexer.
2. _Commit small and often_, with clear messages such as Add regex for identifiers. Every member must have visible commits.
3. _Open a Pull Request_ when your work is ready. At least one other member reviews it before the leader merges.
4. _Primarily edit your assigned files. Coordinate with the file owner before modifying shared or assigned files.
5. _Pull before you start work:_ git pull origin main
6. _Weekly update:_ by the end of each week, add docs/progress/week-XX.md and a line in docs/contributions.md.
7. _Test your phase_ with at least one valid and one invalid Zara program before opening a PR.
8. _Write your own section_ of the technical report as you finish each phase, not at the end.

## Links

- Video: (YouTube link)
