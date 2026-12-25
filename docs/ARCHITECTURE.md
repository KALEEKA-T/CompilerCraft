# CompilerCraft Architecture

## System overview

CompilerCraft is a browser-based teaching environment backed by a Flask application. The browser submits source text to the compile API; the compiler engine processes the source and returns structured JSON for each visible learning phase.

```text
Browser editor
    |
    | POST /api/compile { code }
    v
Flask API (input validation, error boundary)
    |
    v
Lexer -> Token stream -> Recursive-descent parser -> AST
    |                                              |
    |                                              v
    +------------------------------------> Semantic/type validation
                                                   |
                                                   v
                                           Scoped interpreter
                                                   |
                       +---------------------------+---------------------+
                       |                           |                     |
                       v                           v                     v
                 Scoped symbol table          Runtime output        TAC / IR
                                                                          |
                                                                          v
                                                               IR optimization passes
                                                                          |
                                                                          v
                                                              Illustrative bytecode
    |
    v
JSON response -> Workspace panels and visualizations
```

## Components

- `app.py`: Flask routes, request validation, JSON responses and health endpoint.
- `compiler/engine.py`: lexer, parser, AST representation, evaluator, type checks, TAC generation and conservative optimization.
- `templates/`: landing page and interactive studio.
- `static/js/script.js`: API client, tab navigation and safe DOM rendering.
- `static/css/`: responsive landing and studio styles.
- `tests/`: compiler and HTTP endpoint regression tests.

## Compile request lifecycle

1. The API accepts a JSON or form payload containing source text.
2. Empty input and inputs over 20,000 characters are rejected.
3. The lexer emits tokens with line and column positions.
4. The parser builds an AST according to operator precedence.
5. The evaluator checks declarations, assignments, expression operations and runtime errors.
6. The compiler emits symbol metadata, TAC, optimized TAC and illustrative bytecode.
7. Functions execute with isolated call frames, typed parameters, validated return values and a bounded call depth.
8. The IR builder lowers expressions to temporaries and control flow to labels, conditional branches and jumps. Basic blocks are exposed for inspection.
9. The optimizer performs conservative literal constant folding and propagates known constants within straight-line regions. The bytecode view remains illustrative rather than executable machine code.
10. The API returns structured JSON. Expected compiler errors are returned as client errors; unexpected exceptions are logged and hidden behind a generic response.

## Design boundaries

CompilerCraft is a teaching compiler for a small C-like language. It is not a C compiler, does not generate native machine code and does not execute operating-system commands. Its bytecode is illustrative. These boundaries are deliberate and should remain explicit in demonstrations and technical documentation.

## Extension strategy

Add new syntax in vertical slices: tokens, grammar, AST, semantic rules, runtime, IR lowering, UI rendering and regression tests. Preserve the distinction between the executable interpreter and illustrative bytecode. Keep optimization conservative around branches, loops and calls.
