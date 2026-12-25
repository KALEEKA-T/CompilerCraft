# CompilerCraft Language Specification

This document describes the implemented educational language subset. It is not a specification for ISO C.

## Types and declarations

Supported declaration keywords: `int`, `float`, `double`, `char`, `string`, `bool`.

Examples:

```c
int attempts = 3;
float ratio = 0.5;
double distance = 12.75;
char grade = 'A';
string greeting = "Hello";
bool enabled = true;
```

- `int` accepts integer values but not booleans.
- `float` and `double` accept integer or floating-point numeric values.
- `char` accepts a one-character string.
- `string` accepts string values.
- `bool` accepts `true` or `false`.
- Reassignment must preserve the declared type.

## Statements

```ebnf
program       = { statement } ;
statement     = declaration | assignment | print_statement | if_statement | while_statement ;
declaration   = type, identifier, "=", expression, ";" ;
assignment    = identifier, "=", expression, ";" ;
print_statement = "print", "(", expression, ")", ";" ;
if_statement  = "if", "(", expression, ")", block, [ "else", block ] ;
while_statement = "while", "(", expression, ")", block ;
block         = "{", { statement }, "}" ;
type          = "int" | "float" | "double" | "char" | "string" | "bool" ;
```

## Expressions

Supported primaries are numeric/string/character literals, Boolean literals, identifiers and parenthesized expressions. Unary plus and minus are supported for numeric values.

Operators, from lower to higher precedence:

| Precedence | Operators |
|---:|---|
| 1 | `||` |
| 2 | `&&` |
| 3 | `==`, `!=` |
| 4 | `<`, `<=`, `>`, `>=` |
| 5 | `+`, `-` |
| 6 | `*`, `/`, `%` |

Logical AND and OR use short-circuit evaluation. `if` and `while` conditions must evaluate to Boolean values. `while` loops are capped at 1,000 iterations per loop execution and nested loop depth is capped at 32 to keep the hosted teaching environment responsive. Arithmetic operators require numeric operands. Division and modulo by zero produce a runtime diagnostic.

## Lexical conventions

- Identifiers begin with an ASCII/Unicode alphabetic character or underscore as accepted by Python's character predicates, followed by alphanumeric characters or underscores.
- Numeric literals are integers or decimal numbers with digits on both sides of the decimal point.
- Strings use double quotes; character literals use single quotes and contain exactly one character.
- Single-line comments begin with `//`.
- Statements end with semicolons.

## Deliberate exclusions

The current grammar does not include functions, arrays, pointers, structs, imports, file I/O, `break` / `continue`, or native machine-code generation. Blocks currently execute in the same global variable scope; lexical block scopes are not yet implemented.
