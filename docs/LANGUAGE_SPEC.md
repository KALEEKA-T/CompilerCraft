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
program       = { function | statement } ;
statement     = declaration | assignment | print_statement | return_statement | block | if_statement | while_statement ;
declaration   = type, identifier, "=", expression, ";" ;
assignment    = identifier, "=", expression, ";" ;
print_statement = "print", "(", expression, ")", ";" ;
if_statement  = "if", "(", expression, ")", block, [ "else", block ] ;
while_statement = "while", "(", expression, ")", block ;
function       = type, identifier, "(", [ parameters ], ")", block ;
parameters     = parameter, { ",", parameter } ;
parameter      = type, identifier ;
return_statement = "return", expression, ";" ;
block         = "{", { statement }, "}" ;
type          = "int" | "float" | "double" | "char" | "string" | "bool" ;
```

## Functions

Functions are declared at file scope using a supported return type and typed parameters. Calls are expressions and may be nested or recursive. Arguments are evaluated left-to-right; argument count and parameter types are checked at runtime. Every function must return a value compatible with its declared return type. `return` is valid only inside a function. The interpreter limits call depth to 64.

```c
int add(int left, int right) {
    return left + right;
}

int total = add(4, 5);
print(total);
```

## Lexical scopes

The global program has a global scope. Every explicit block, `if` branch and `while` iteration creates a nested lexical scope. A declaration is visible from its declaration point to the end of its scope. Inner scopes may shadow outer names; duplicate declarations in the same scope are rejected. Assignment resolves the nearest visible binding. Function calls receive the global scope and a fresh parameter/local scope; caller-local variables are not captured.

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

The current grammar does not include arrays, pointers, structs, imports, file I/O, `break` / `continue`, void functions, closures, or native machine-code generation. The runtime is an educational interpreter, not a full C implementation.
