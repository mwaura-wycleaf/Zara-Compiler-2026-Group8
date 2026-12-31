# Zara Grammar

(Agree on this as a group. Weeks 3, 4 and 5 depend on it.)
# Zara Grammar (Group 8)

**Status:** Weeks 1 to 3. Covers lexical rules, declarations, expressions,
statements, functions and classes. The recursive descent parser
(`src/recursive_parser.py`) implements exactly these rules.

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
| DOT | `.` | Member access and method calls. |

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

### 4.1 Program, declarations, functions and classes

```
program        ->  { top_level }
top_level      ->  class_decl | function_decl | declaration

declaration    ->  simple_decl | array_decl | stack_decl
simple_decl    ->  type IDENT [ "=" expression ] ";"
array_decl     ->  "array" type IDENT "[" INT_LIT "]" ";"
stack_decl     ->  "stack" type IDENT ";"
type           ->  "int" | "float" | "string" | IDENT       (IDENT = class name)

function_decl  ->  ( type | "void" ) IDENT "(" [ params ] ")" block
params         ->  param { "," param }
param          ->  type IDENT

class_decl     ->  "class" IDENT [ "extends" IDENT ] "{" { member } "}"
member         ->  declaration | function_decl
```

Examples:

```
int x = 5;
float price;
string name = "Zara";
array int nums[10];
stack float history;
Dog d = new Dog();

int add(int a, int b) {
    return a + b;
}

class Dog extends Animal {
    int bark() { return legs + 1; }
}
```

### 4.2 Statements

```
block          ->  "{" { statement } "}"
statement      ->  declaration | block | if_stmt | do_while_stmt
                 | for_stmt | return_stmt | expr_stmt
if_stmt        ->  "if" "(" expression ")" statement [ "else" statement ]
do_while_stmt  ->  "do" statement "while" "(" expression ")" ";"
for_stmt       ->  "for" "(" ( declaration | expr_stmt | ";" )
                       [ expression ] ";" [ expression ] ")" statement
return_stmt    ->  "return" [ expression ] ";"
expr_stmt      ->  expression ";"
```

An `else` always belongs to the nearest unmatched `if` (the "dangling else"
rule). In `if (a) if (b) x = 1; else x = 2;` the `else` pairs with `if (b)`.

### 4.3 Expressions

```
expression      ->  assignment
assignment      ->  equality [ "=" assignment ]
equality        ->  comparison { "==" comparison }
comparison      ->  addition { ( ">" | "<" ) addition }
addition        ->  multiplication { ( "+" | "-" ) multiplication }
multiplication  ->  unary { ( "*" | "/" ) unary }
unary           ->  "-" unary  |  postfix
postfix         ->  primary { "(" [ arguments ] ")"
                            | "[" expression "]"
                            | "." IDENT }
primary         ->  INT_LIT | FLOAT_LIT | STRING_LIT | IDENT
                 |  "(" expression ")"
                 |  "new" IDENT "(" [ arguments ] ")"
arguments       ->  expression { "," expression }
```

The left side of `=` must be a variable, an array element or a field
(`x`, `nums[0]`, `p.x`). Any other left side (for example `5 = x`) is a syntax
error ("invalid assignment target").

### 4.4 Precedence and associativity

| Level (loosest to tightest) | Operators | Associativity |
|-----------------------------|-----------|---------------|
| 1 | `=` | Right |
| 2 | `==` | Left |
| 3 | `>` `<` | Left |
| 4 | `+` `-` | Left |
| 5 | `*` `/` | Left |
| 6 | unary `-` | Right |
| 7 | calls `()`, indexing `[]`, member access `.` | Left |
| 8 | literals, identifiers, `( )`, `new` | n/a |

Examples:

| Source | Groups as |
|--------|-----------|
| `a + b * 2` | `a + (b * 2)` |
| `x > 1 + 2` | `x > (1 + 2)` |
| `10 - 4 - 3` | `(10 - 4) - 3` |
| `a = b = 5` | `a = (b = 5)` |
| `-x * 2` | `(-x) * 2` |
| `d.bark() + 1` | `(d.bark()) + 1` |

### 4.5 Stack operations

Stacks have no special syntax. `push` and `pop` are method calls on a stack
variable, parsed by the rules above:

```
history.push(2.5);
float top = history.pop();
```

The semantic analyzer (Week 5) checks that the pushed value matches the
stack's element type.

## 5. Limitations (by design)

- `void` can only be a function return type, not a variable type.
- Functions cannot be declared inside blocks (only at top level or in classes).
- Classes cannot be nested.
- Array parameters are not supported; parameters are `int`, `float`,
  `string` or a class type.
- No `<=`, `>=`, `!=`, logical operators, `break` or `continue`.

## 6. Design decisions log

| # | Decision | Reason |
|---|----------|--------|
| 1 | Array and Stack use keyword plus type: `array int a[5];`, `stack float s;` | `<` and `>` are also operators, so generic syntax would clash. |
| 2 | Declaration syntax is C-style: `int x = 5;` | Familiar; fixed by the group. |
| 3 | Initial value is optional | Allows `int x;`. |
| 4 | Symbol table stores type information only | Values belong to a runtime, not a compiler. |
| 5 | Added `+`, `<` and unary `-` | See section 2. |
| 6 | Implementation language is Python | Group decision. |
| 7 | Stack `push`/`pop` are method calls | Reuses the call and member-access rules; no extra syntax. |
| 8 | Class names are valid types: `Dog d = new Dog();` | Needed for objects (Week 9). A class name followed by a name starts a declaration. |
| 9 | Assignment target is checked after parsing the left side | Keeps the parser one-pass and gives a clear error message. |
| 10 | Dangling `else` binds to the nearest `if` | Standard rule; natural in recursive descent. |

## 7. Test programs

Valid programs are in `samples/week1.zara` and `samples/week3.zara`.
Programs with deliberate errors are in `samples/week3_errors.zara`.

Must be rejected by the parser:

```
int = 5;               // missing identifier
array nums[10];        // missing element type
stack float s[3];      // stacks have no size
int x = ;              // missing expression
void v;                // void is not a variable type
5 = x;                 // invalid assignment target
```

Must produce a lexical error token:

```
int x = 5 @ 3;         // illegal character
string s = "unclosed;  // unterminated string
```