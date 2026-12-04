# CompilerCraft — Interactive Compiler Design Studio

CompilerCraft is a browser-based, Flask-powered learning environment that demonstrates a small, safe C-like language from source code through execution and intermediate representations.

## Live Demo

**Try CompilerCraft here:** https://compilercraft-production.up.railway.app/

The live application is deployed on Railway. Open the link to use the interactive compiler studio directly in your browser.

## Features

- Responsive IDE with starter examples, line numbers, tab indentation and compile feedback.
- Lexer with token classes, line/column positions, comments, strings and character literals.
- Recursive-descent parser with arithmetic, comparison and logical expression precedence.
- AST visualization for declarations, assignments, print statements and expressions.
- Semantic checks for duplicate declarations and undefined variables.
- Symbol table and final variable environment.
- Safe interpreter for the supported language subset (no Python eval, shell or arbitrary code execution).
- Three-address-code generation, conservative numeric constant folding and illustrative stack bytecode.
- Practice question and readable syntax/semantic/runtime errors.

## Language quick start

```c
int apples = 12;
int oranges = 8;
int total = apples + oranges;
print(total);

total = total * 2;
print(total);
```

Supported declarations use `int`, `float`, `double`, `char`, `string` and `bool`. Statements include variable declarations with initializers, assignments and `print(expression);`. Expressions support parentheses, unary signs, arithmetic, comparisons and logical operators. Every statement ends in a semicolon. Single-line comments use `//`.

## Run locally

Windows PowerShell:
```powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Linux / macOS:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000.

## Test

```bash
python -m pip install pytest
python -m pytest -q
```

## API

- `POST /api/compile` — JSON body: `{"code":"int x = 2 + 3; print(x);" }`. Returns tokens, AST, symbols, runtime output/environment, TAC, optimized TAC and educational bytecode.
- `GET /api/examples` — starter source snippets.
- `GET /health` — service health check.

## Deployment

The included `Procfile` starts Gunicorn. Configure the host to run `gunicorn app:app --bind 0.0.0.0:$PORT`.

## Scope and limitations

This is an educational compiler subset, not a full C implementation. It does not yet support functions, loops, conditionals, arrays, nested scopes, pointers, full C type checking, native machine-code generation or a real CPU/OS runtime. The bytecode view is an illustrative output format, not executable native code.
