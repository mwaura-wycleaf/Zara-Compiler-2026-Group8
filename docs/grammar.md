

\# Zara Programming Language Grammar



\## 1. Language conventions



\- Case-sensitive identifiers.

\- Statements end with semicolons.

\- Code blocks use curly braces.

\- Function declarations use the `function` keyword.

\- Single-line comments begin with `//`.



\## 2. Data types



Integer

Float

String

Boolean

Array

Stack



\## 3. Lexical elements



Keywords:

Integer, Float, String, Boolean, Array, Stack,

function, if, else, for, do, while, return,

true, false



Identifiers:

\[letter or underscore] followed by letters, digits or underscores.



Literals:

Integer numbers, floating-point numbers,

strings, true and false.



\## 4. Grammar (EBNF)



program             = { declaration } ;



declaration         = variableDeclaration

&#x20;                   | functionDeclaration

&#x20;                   | statement ;



variableDeclaration = type identifier \[ "=" expression ] ";" ;



type                = "Integer" | "Float" | "String"

&#x20;                   | "Boolean" | "Array" | "Stack" ;



functionDeclaration = "function" identifier

&#x20;                     "(" \[ parameters ] ")" block ;



parameters          = parameter { "," parameter } ;



parameter           = type identifier ;



block               = "{" { declaration } "}" ;



statement           = assignment

&#x20;                   | ifStatement

&#x20;                   | forStatement

&#x20;                   | doWhileStatement

&#x20;                   | returnStatement

&#x20;                   | block

&#x20;                   | expressionStatement ;



assignment          = identifier "=" expression ";" ;



ifStatement         = "if" "(" expression ")" block

&#x20;                     \[ "else" block ] ;



forStatement        = "for" "("

&#x20;                     \[ forInitializer ] ";"

&#x20;                     \[ expression ] ";"

&#x20;                     \[ forUpdate ]

&#x20;                     ")" block ;



forInitializer      = variableDeclarationNoSemicolon

&#x20;                   | assignmentNoSemicolon ;



forUpdate           = assignmentNoSemicolon ;



doWhileStatement    = "do" block "while"

&#x20;                     "(" expression ")" ";" ;



returnStatement     = "return" \[ expression ] ";" ;



expressionStatement = expression ";" ;



expression          = logicalOr ;



logicalOr           = logicalAnd { "||" logicalAnd } ;



logicalAnd          = equality { "\&\&" equality } ;



equality            = comparison

&#x20;                     { ("==" | "!=") comparison } ;



comparison          = term

&#x20;                     { ("<" | ">" | "<=" | ">=") term } ;



term                = factor { ("+" | "-") factor } ;



factor              = unary { ("\*" | "/" | "%") unary } ;



unary               = ("!" | "-") unary

&#x20;                   | primary ;



primary             = number
                    | string
                    | boolean
                    | functionCall
                    | identifier
                    | "(" expression ")"
                    | arrayLiteral ;

functionCall        = identifier "(" [ arguments ] ")" ;

arguments           = expression { "," expression } ;

number              = integerLiteral | floatLiteral ;

string              = stringLiteral ;

boolean             = "true" | "false" ;

arrayLiteral        = "[" [ expression
                    { "," expression } ] "]" ;
