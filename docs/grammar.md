# Zara Grammar (Group 8)

**Status:** Week 1 version. Covers lexical rules, declarations and expressions.
Statements, functions and classes will be added in later commits (see section 5).

**Rule:** Any change to this file must be agreed by all members, because the
lexer, both parsers and the semantic analyzer depend on it.

## 1. Notation (EBNF)

| Symbol | Meaning |
|--------|---------|
| `->` | "is made of" |
| `\|` | or |
| `"text"` | a literal token |
| `lowercase` | another grammar rule |
| `UPPERCASE` | a token class from the lexer (e.g. `IDENT`, `INT_LIT`) |
| `[ ... ]` | optional (zero or one time) |
| `{ ... }` | repetition (zero or more times) |
| `( ... )` | grouping |

## 2. Extensions to the assignment brief

The brief lists these operators: `=  *  /  -  >  ==`. The group added:

| Extension | Reason |
|-----------|--------|
| `+` (addition) | Needed for basic arithmetic. |
| `<` (less than) | Allows natural loop conditions such as `i < 10`. |
| Unary `-` | Allows negative values such as `-5` and `-x`. |

These extensions have been confirmed with the lecturer.

## 3. Lexical rules (tokens)

### 3.1 Keywords (reserved, cannot be used as identifiers)

```
int  float  string  array  stack  void
if  else  do  while  for  return
class  extends  new
```

Keywords for classes and objects are reserved now so that Week 9 does not
break existing programs.

### 3.2 Operators and delimiters

| Token | Lexeme | Notes |
|-------|--------|-------|
| ASSIGN | `=` | |
| EQ | `==` | Match before `=` (longest match). |
| GT | `>` | |
| LT | `<` | |
| PLUS | `+` | |
| MINUS | `-` | Used as both binary and unary; the parser decides. |
| STAR | `*` | |
| SLASH | `/` | |
| LPAREN, RPAREN | `(` `)` | |
| LBRACE, RBRACE | `{` `}` | |
| LBRACKET, RBRACKET | `[` `]` | |
| SEMI | `;` | |
| COMMA | `,` | |
| DOT | `.` | Member access (Week 9). |

### 3.3 Literals and identifiers

```
INT_LIT      ->  digit { digit }
FLOAT_LIT    ->  digit { digit } "." digit { digit }
STRING_LIT   ->  '"' { any character except '"' and newline } '"'
IDENT        ->  ( letter | "_" ) { letter | digit | "_" }
```

- Match `FLOAT_LIT` before `INT_LIT` so that `3.14` is not split.
- An identifier is checked against the keyword list after it is matched.
- Strings have no escape sequences.

### 3.4 Whitespace and comments

- Spaces, tabs and newlines are skipped (newlines still increase the line count).
- Single-line comments start with `//` and run to the end of the line.

### 3.5 Lexical errors

Any character that matches no rule (e.g. `@`, `#`) and any unterminated
string produce an `ERROR` token. The lexer reports it and continues.

## 4. Syntax rules

### 4.1 Program and declarations

```
program      ->  { declaration }
declaration  ->  simple_decl | array_decl | stack_decl
simple_decl  ->  type IDENT [ "=" expression ] ";"
array_decl   ->  "array" type IDENT "[" INT_LIT "]" ";"
stack_decl   ->  "stack" type IDENT ";"
type         ->  "int" | "float" | "string"
```

Examples:

```
int x = 5;
float price;
string name = "Zara";
array int nums[10];
stack float history;
```

### 4.2 Expressions

```
expression      ->  assignment
assignment      ->  IDENT "=" assignment  |  equality
equality        ->  comparison { "==" comparison }
comparison      ->  addition { ( ">" | "<" ) addition }
addition        ->  multiplication { ( "+" | "-" ) multiplication }
multiplication  ->  unary { ( "*" | "/" ) unary }
unary           ->  "-" unary  |  primary
primary         ->  INT_LIT | FLOAT_LIT | STRING_LIT | IDENT
                 |  "(" expression ")"
```

### 4.3 Precedence and associativity

| Level (loosest to tightest) | Operators | Associativity |
|-----------------------------|-----------|---------------|
| 1 | `=` | Right |
| 2 | `==` | Left |
| 3 | `>` `<` | Left |
| 4 | `+` `-` | Left |
| 5 | `*` `/` | Left |
| 6 | unary `-` | Right |
| 7 | literals, identifiers, `( )` | n/a |

Examples:

| Source | Groups as |
|--------|-----------|
| `a + b * 2` | `a + (b * 2)` |
| `x > 1 + 2` | `x > (1 + 2)` |
| `10 - 4 - 3` | `(10 - 4) - 3` |
| `a = b = 5` | `a = (b = 5)` |
| `-x * 2` | `(-x) * 2` |

## 5. Still to be added

### Statements, blocks, functions, classes

Planned rules (to be added in the Week 3 and Week 9 commits):

- blocks `{ ... }`
- `if` / `else`
- `do` ... `while`
- `for`
- `return`
- expression statements
- function and method declarations
- class declarations with `extends`

### Known gaps in the expression grammar

- Function calls: `IDENT "(" [ arguments ] ")"`
- Array indexing: `IDENT "[" expression "]"`
- Assignment to array elements (`nums[0] = 1`), since `assignment` currently only allows an `IDENT` on the left
- Stack operations (`push`, `pop`): syntax still to be decided
- Member access and object creation: `obj.field`, `new ClassName()`

## 6. Design decisions log

| # | Decision | Reason |
|---|----------|--------|
| 1 | Array and Stack use keyword plus type: `array int a[5];`, `stack float s;` | `<` and `>` are also operators, so generic syntax would clash. |
| 2 | Declaration syntax is C-style: `int x = 5;` | Familiar; fixed by the group. |
| 3 | Initial value is optional | Allows `int x;`. |
| 4 | Symbol table stores type information only | Values belong to a runtime, not a compiler. |
| 5 | Added `+`, `<` and unary `-` | See section 2. |
| 6 | Implementation language is Python | Group decision. |

## 7. Test programs

Valid:

```
int a = 1 + 2 * 3;
float f = -2.5;
array int nums[10];
stack string names;
```

Invalid (must be rejected by the parser):

```
int = 5;               // missing identifier
array nums[10];        // missing element type
stack float s[3];      // stacks have no size
int x = ;              // missing expression
```

Invalid at the lexer (must produce an error token):

```
int x = 5 @ 3;         // illegal character
string s = "unclosed;  // unterminated string
```