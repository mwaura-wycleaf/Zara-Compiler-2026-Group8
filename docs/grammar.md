
# Zara Grammar

**Status:** Initial proposal - pending group agreement.

This document defines the proposed syntax for the Zara programming language. It will guide the lexer, recursive descent parser, bottom-up parser, and semantic analyser.

## 1. Basic Syntax Conventions

- Zara uses explicit data type declarations.
- Statements end with a semicolon (`;`).
- Code blocks are enclosed in curly braces (`{ }`).
- Identifiers name variables and functions.
- Keywords are case-sensitive.

## 2. Supported Data Types

| Data type | Description |
|---|---|
| Integer | Whole numbers |
| Float | Decimal numbers |
| String | Text values |
| Array | Collection of values |
| Stack | Stack data structure |

## 3. Variable Declarations

Variables must declare their data type before their identifier.

```zara
Integer age = 21;
Float price = 99.5;
String name = "Wycliff";
Array marks = [70, 80, 90];
Stack history = [];
```

## 4. Initial Grammar Rules (EBNF)

```ebnf
program              ::= declaration*

declaration          ::= variable_declaration
                       | function_declaration

variable_declaration ::= type IDENTIFIER "=" expression ";"

type                 ::= "Integer"
                       | "Float"
                       | "String"
                       | "Array"
                       | "Stack"

function_declaration ::= "function" IDENTIFIER
                         "(" parameter_list? ")" block

parameter_list       ::= parameter ("," parameter)*

parameter            ::= type IDENTIFIER

block                ::= "{" statement* "}"

statement            ::= variable_declaration
                       | block

expression           ::= IDENTIFIER
                       | NUMBER
                       | STRING_LITERAL
                       | collection_literal

collection_literal   ::= "[" (expression ("," expression)*)? "]"
```

## 5. Notes and Pending Decisions

This is an initial proposal, not the complete Zara grammar.

The group must agree on and extend the following:

- Arithmetic and comparison expressions.
- Assignment statements.
- If-else, do-while, and for loops.
- Function return types and return statements.
- Array and Stack operations.
- Classes, objects, methods, and inheritance.
- Operator precedence and associativity.

The grammar will be updated as these decisions are agreed upon and implemented.
