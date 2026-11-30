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
1. Install Python 3.11 or newer and Git.
2. Clone the repo: git clone <repo-url> then cd Zara-Compiler-2026-GroupX
3. Install tools: pip install pytest

## How to Run
- Compile a Zara program: python src/main.py samples/week1.zara
- Run all tests: pytest tests/

## How to Run
(Add the command to compile a .zara file here)

## Team Workflow (read before you commit)
1. *Never commit straight to main.* Create your own branch, for example feature/week2-lexer.
2. *Commit small and often*, with clear messages such as Add regex for identifiers. Every member must have visible commits.
3. *Open a Pull Request* when your work is ready. At least one other member reviews it before the leader merges.
4. *Only edit your own files* (see the file table). Ask the owner if you need a change in someone else's file.
5. *Pull before you start work:* git pull origin main
6. *Weekly update:* by the end of each week, add docs/progress/week-XX.md and a line in docs/contributions.md.
7. *Test your phase* with at least one valid and one invalid Zara program before opening a PR.
8. *Write your own section* of the technical report as you finish each phase, not at the end.
## Links
- Video: (YouTube link)
