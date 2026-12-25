# CompilerCraft — Interactive Compiler Design Studio

<p align="center">
  <strong>Explore how a program moves from source code to execution.</strong><br/>
  A browser-based compiler learning studio built with Python, Flask and JavaScript.
</p>

<p align="center">
  <a href="https://compilercraft-production.up.railway.app/"><img alt="Live Demo" src="https://img.shields.io/badge/Live%20Demo-Open%20CompilerCraft-16a085?style=for-the-badge"></a>
  <a href="https://github.com/KALEEKA-T/CompilerCraft/actions/workflows/tests.yml"><img alt="Tests" src="https://github.com/KALEEKA-T/CompilerCraft/actions/workflows/tests.yml/badge.svg"></a>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Flask" src="https://img.shields.io/badge/Flask-3.1-black?logo=flask">
  <img alt="License" src="https://img.shields.io/badge/License-Not%20specified-lightgrey">
</p>

<p align="center">
  <a href="https://compilercraft-production.up.railway.app/"><strong>Launch Live Application →</strong></a>
  &nbsp;·&nbsp;
  <a href="#getting-started">Run Locally</a>
  &nbsp;·&nbsp;
  <a href="#compiler-pipeline">Explore the Pipeline</a>
</p>

---

## Overview

CompilerCraft is an interactive compiler-design studio for learning the core stages of a small, educational C-like language. Write a program in the browser, compile it, run it in a safe interpreter, and inspect the intermediate results in one workspace.

The project brings together compiler concepts that are often taught separately: lexical analysis, parsing, semantic checks, symbol management, interpretation, intermediate-code generation, optimization and educational code generation.

## Screenshots & Visual Tour

### Compiler pipeline

The diagram below summarizes the stages and outputs exposed by the workspace.

![CompilerCraft compiler pipeline](docs/assets/compiler-pipeline.svg)

### Live application screenshots

These screenshots are captured automatically from the deployed Railway website using a headless Chromium browser and Playwright. The workflow loads the live workspace, compiles a sample program, and captures the actual UI.

| Workspace | Parser & AST |
|---|---|
| ![CompilerCraft live workspace](docs/screenshots/workspace.png) | ![CompilerCraft AST and symbols](docs/screenshots/ast-and-symbols.png) |

**Runtime and execution results**

![CompilerCraft runtime output](docs/screenshots/runtime-and-codegen.png)

Screenshots are refreshed by [Capture live application screenshots](.github/workflows/capture-screenshots.yml) on pushes to `main` (except screenshot-only commits) and can also be run manually from GitHub Actions.

## Key Features

| Area | What you can explore |
|---|---|
| **Source editor** | Starter programs, line numbers, tab indentation, compile feedback |
| **Lexical analysis** | Lexemes, token categories, source line and column |
| **Parsing & AST** | Recursive-descent parsing and a visual abstract syntax tree |
| **Semantic checks** | Lexical scope resolution, same-scope redeclaration checks, typed assignments and function signature validation |
| **Symbol table** | Identifier, declared type, value, lexical scope and nesting depth |
| **Runtime** | Educational interpretation, printed output, final variable environment and short-circuit logical evaluation |
| **Intermediate code** | Three-address instructions, labels, conditional branches, jumps, calls, returns and basic blocks |
| **Optimization** | Conservative constant folding and straight-line constant propagation |
| **Code generation** | Illustrative stack-machine bytecode |
| **Practice lab** | Short knowledge check with immediate feedback |

## Compiler Pipeline

![CompilerCraft pipeline](docs/assets/compiler-pipeline.svg)

1. **Source** — enter a program in the browser editor.
2. **Lexical analysis** — convert source characters into tokens with source positions.
3. **Parsing** — build an abstract syntax tree (AST) using expression precedence.
4. **Semantic validation** — detect duplicate declarations and references to undeclared variables.
5. **Runtime** — interpret the supported program subset and collect output and variable values.
6. **Intermediate representation** — generate three-address instructions.
7. **Optimization** — apply a conservative constant-folding pass to supported numeric TAC expressions.
8. **Code generation** — display illustrative stack-machine instructions.

## Example Program

```c
int apples = 12;
int oranges = 8;
int total = apples + oranges;
print(total);

total = total * 2;
print(total);
```

Expected output:

```text
20
40
```

## Technology Stack

| Layer | Technologies |
|---|---|
| Backend & compiler engine | Python, Flask |
| Frontend | HTML5, CSS3, JavaScript |
| Compiler concepts | Lexer, recursive-descent parser, AST, semantic checks, interpreter, TAC, constant folding, stack bytecode |
| Testing | pytest, GitHub Actions |
| Deployment | Gunicorn, Railway |

## Getting Started

### Prerequisites

- Python 3.11 or newer
- Git
- A modern web browser

### 1. Clone the repository

```bash
git clone https://github.com/KALEEKA-T/CompilerCraft.git
cd CompilerCraft
```

### 2. Create and activate a virtual environment

**Windows PowerShell**
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Start the application

```bash
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

For a production-style local run using the included Gunicorn dependency:

```bash
gunicorn app:app --bind 0.0.0.0:5000
```

## Running Tests

Install pytest and run the test suite:

```bash
python -m pip install pytest
python -m pytest -q
```

GitHub Actions runs the test suite on pushes to `main` and feature branches, and on pull requests targeting `main`.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/compile` | Compile and execute source code; returns tokens, AST, symbols, environment, output, TAC, optimized TAC, bytecode and metrics |
| `GET` | `/api/examples` | Retrieve starter source examples |
| `GET` | `/health` | Service health response |

Example request:

```bash
curl -X POST http://127.0.0.1:5000/api/compile \
  -H "Content-Type: application/json" \
  -d '{"code":"int x = 2 + 3; print(x);"}'
```

## Repository Structure

```text
CompilerCraft/
├── app.py                    # Flask application and HTTP endpoints
├── compiler/
│   └── engine.py              # Integrated compiler pipeline and interpreter
├── static/
│   ├── css/                   # Application styles
│   └── js/script.js            # Workspace interactions and result rendering
├── templates/
│   ├── index.html             # Landing page
│   └── dashboard.html         # Interactive compiler studio
├── tests/
│   └── test_compiler.py       # Compiler and route tests
├── docs/
│   └── assets/
│       └── compiler-pipeline.svg
├── requirements.txt
├── Procfile
└── README.md
```

## Language Support & Scope

CompilerCraft implements a deliberately small educational language subset.

**Currently supported**
- Declarations with initializers using `int`, `float`, `double`, `char`, `string` and `bool`.
- Boolean literals (`true`, `false`) and logical operators (`&&`, `||`).
- Variable reassignment with declared-type validation.
- `print(expression);`, parentheses, unary signs, arithmetic and comparison operators.
- Single-line `//` comments and source-positioned tokens.
- Readable syntax, semantic, type and runtime diagnostics.
- Short-circuit evaluation for logical AND and OR.

**Not currently implemented**
- Functions, loops, conditionals, arrays and nested scopes.
- Pointers and complete C type checking.
- Native machine-code generation or execution on a real CPU/OS.
- A production-grade optimizer or a full C compiler.

The bytecode panel is an illustrative educational representation, not native executable machine code. The optimizer currently demonstrates conservative constant folding; it is not a broad optimization framework. The interpreter is intentionally restricted to the language grammar documented in [the language specification](docs/LANGUAGE_SPEC.md).

## Deployment

The application is configured for Gunicorn through the root `Procfile` and is deployed on Railway.

- **Live application:** https://compilercraft-production.up.railway.app/
- **Source repository:** https://github.com/KALEEKA-T/CompilerCraft

Deployment availability depends on the hosting provider and its plan/usage limits.

## Future Improvements

See [Architecture](docs/ARCHITECTURE.md), [Language Specification](docs/LANGUAGE_SPEC.md) and [Security Model](docs/SECURITY.md) for implementation boundaries and extension points.

## Author

**Kaleeka Tiwari**  
B.Tech — Computer Science & Engineering (Cyber Security)

- GitHub: [@KALEEKA-T](https://github.com/KALEEKA-T)
- Project: [CompilerCraft](https://github.com/KALEEKA-T/CompilerCraft)
- Live Demo: [Open CompilerCraft](https://compilercraft-production.up.railway.app/)

---

<p align="center"><sub>Built as an interactive learning project to make compiler design concepts easier to explore.</sub></p>
