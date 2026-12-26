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

After a production deployment, run [Capture live application screenshots](.github/workflows/capture-screenshots.yml) manually from GitHub Actions. The workflow waits until the functions-enabled compiler is live before capturing the workspace.

## Recruiter Quick Tour

The fastest way to evaluate the project is to open the [live studio](https://compilercraft-production.up.railway.app/) and follow this workflow:

1. Start in **Overview** and load the **Functions** starter program.
2. Compile it to execute the program and populate the compiler pipeline.
3. Open **Lexical Analyzer** to inspect source-positioned tokens.
4. Open **Parser & AST** and **Symbol Table** to inspect structure and scope metadata.
5. Open **Runtime** to review the program output and final environment.
6. Open **Three Address Code**, **Optimization** and **Code Generation** to compare the intermediate and backend representations.
7. Move between Overview and phases in any order; the current source is analyzed automatically when a phase needs fresh results.

The application also provides a dedicated editor and starter-program selector inside each compiler workspace. The same source can therefore be explored from the Overview editor or analyzed directly within a phase workspace.

## Engineering Highlights

- **End-to-end pipeline:** source text is processed through lexical analysis, recursive-descent parsing, semantic checks, interpretation, intermediate representation and backend teaching output.
- **Explicit scope model:** nested blocks support shadowing; function calls use isolated local frames.
- **Control-flow representation:** conditionals, loops, calls and returns are represented with labels, branches, jumps and basic blocks.
- **Conservative optimization:** literal arithmetic is folded and temporary constants are propagated only within straight-line regions.
- **Regression coverage:** GitHub Actions runs the Python test suite on Python 3.11–3.14 and checks frontend JavaScript syntax.
- **Documented boundaries:** the runtime is an educational interpreter and the generated stack-machine listing is illustrative bytecode, not native machine code.

## Key Features

| Area | What you can explore |
|---|---|
| **Source editor** | Starter programs, line numbers, tab indentation, compile feedback |
| **Lexical analysis** | Lexemes, token categories, source line and column |
| **Parsing & AST** | Recursive-descent parsing and a visual abstract syntax tree |
| **Semantic checks** | Lexical scope resolution, same-scope redeclaration checks, typed assignments and function signature validation |
| **Symbol table** | Identifier, declared type, value, lexical scope and nesting depth, including function frames |
| **Runtime** | Scoped interpretation, typed function calls, printed output, final global environment and bounded execution |
| **Intermediate code** | Three-address instructions, labels, conditional branches, jumps, calls, returns and basic blocks |
| **Optimization** | Conservative constant folding and straight-line temporary constant propagation |
| **Code generation** | Illustrative stack-machine bytecode |
| **Practice lab** | Short knowledge check with immediate feedback |

## Compiler Pipeline

![CompilerCraft pipeline](docs/assets/compiler-pipeline.svg)

1. **Source** — enter a program in the browser editor.
2. **Lexical analysis** — tokenize source with line and column positions.
3. **Parsing** — build an AST for declarations, expressions, blocks, control flow and typed function definitions.
4. **Semantic validation** — resolve names through lexical scopes, enforce declared types, and validate function arguments and return values.
5. **Runtime** — interpret the language with isolated function frames, block scopes, short-circuit evaluation and bounded execution.
6. **Intermediate representation** — emit three-address instructions, temporaries, labels, branches, jumps, function calls and basic blocks.
7. **Optimization** — apply conservative literal constant folding and straight-line temporary constant propagation.
8. **Code generation** — display illustrative stack-machine instructions; this is not native machine code.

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
| Compiler concepts | Lexer, recursive-descent parser, AST, lexical scopes, functions, interpreter, three-address IR, basic blocks, optimization passes, illustrative stack bytecode |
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
- Typed declarations and assignments using `int`, `float`, `double`, `char`, `string` and `bool`.
- Boolean literals, short-circuit logical operators, arithmetic, comparisons and unary signs.
- `print`, `if` / `else`, `while`, nested blocks and lexical variable scopes with shadowing.
- Typed functions with parameters, return values, nested calls and bounded recursion.
- Source-positioned tokens and readable syntax, semantic, type and runtime diagnostics.
- Three-address IR with temporaries, function calls, labels, conditional branches, jumps and basic-block grouping.
- Conservative constant folding and straight-line temporary constant propagation.

**Deliberate exclusions**
- Arrays, pointers, structs, imports, file I/O, closures, `break` / `continue` and `void` functions.
- Complete ISO C semantics, native machine-code generation and execution on a real CPU/OS.
- Aggressive optimization such as SSA construction, global data-flow analysis or loop transformations.

The bytecode panel remains an illustrative educational representation, not native executable machine code. CompilerCraft is a focused teaching compiler, not a full C compiler. The exact grammar and implementation boundaries are documented in [the language specification](docs/LANGUAGE_SPEC.md).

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
