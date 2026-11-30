# Zara Compiler: Group X (2026)

Course: CCS 3207 Compiler Construction
Project: Compiler for the Zara programming language

## Group Members

| # | Name | Reg. No. | Role | Responsibilities |
|---|------|----------|------|------------------|
| 1 | Wycliff Ng'ang'a Mwaura| C026-01-0745/2024| Group Leader | Symbol table, semantic analysis, error handling, repo admin, technical report |
| 2 | Masaku John Wambua | C026-01-0775/2024 | Member | Lexer, recursive descent parser, OO features |
| 3 | Elisha Muthomi Kirianki| C026-01-0789/2024 | Member | Bottom-up parser, syntax-directed translation, three-address code |
| 4 | Chris Muchemi Mwangi| C026-01-0779/2024 | Member | Optimization, machine code generation, video, contribution report |

## Supported Zara Features
- Types: Integer, Float, String, Array, Stack
- Operators: =, *, /, -, >, ==
- Control: if-else, do-while, for
- Functions, methods, classes, objects, inheritance

## What Each File Does

### src/ (compiler code)
| File | Owner | Week | Purpose |
|------|-------|------|---------|
| `main.py` | Member 1 | all | Runs all compiler phases on a .zara file |
| `symbol_table.py` | Member 1 | 1 | Stores identifiers (add, update, search, retrieve) |
| `lexer.py` | Member 2 | 2 | Breaks source code into tokens using regex |
| `recursive_parser.py` | Member 2 | 3 | Recursive descent parser |
| `ast_nodes.py` | Member 2 | 3 | Syntax tree node classes used by several phases |
| `bottom_up_parser.py` | Member 3 | 4 | Shift-reduce / LR parser |
| `semantic_analyzer.py` | Member 1 | 5 | Type checking and scope checking |
| `sdt.py` | Member 3 | 6 | Syntax-directed translation |
| `tac_generator.py` | Member 3 | 7 | Generates three-address code |
| `optimizer.py` | Member 4 | 8 | Constant folding, dead code elimination, loop-invariant motion |
| `oop.py` | Member 2 | 9 | Classes, objects and inheritance support |
| `codegen.py` | Member 4 | 10 | Generates assembly / machine code |
| `errors.py` | Member 1 | 11 | Error reporting and recovery |

### tests/
| File | Purpose |
|------|---------|
| `test_member1.py` to `test_member4.py` | Tests for each member's own phases |

### docs/
| File | Purpose |
|------|---------|
| `grammar.md` | The Zara grammar the group agreed on |
| `technical_report.md` | Technical report (each member writes their own section) |
| `contributions.md` | Running log of who did what |
| `progress/` | One weekly progress update per week (week-01.md, week-02.md, ...) |

### samples/
| File | Purpose |
|------|---------|
| `week1.zara` | Sample Zara program for the symbol table demo (more added each week) |

### Other
| File | Purpose |
|------|---------|
| `README.md` | This file |
| `.gitignore` | Stops Python cache and editor files from being committed |

## Setup
(Add install steps here)

## How to Run
(Add the command to compile a .zara file here)

## Links
- Video: (YouTube link)
