# CompilerCraft

CompilerCraft is an interactive, Flask-based compiler design learning studio. It demonstrates the early stages of a small C-like declaration language and makes the intermediate results visible in a browser IDE.

## Studio features

- **Professional IDE layout:** responsive dark workspace with a source editor, file/status indicators, pipeline overview and output tabs.
- **Practical code examples:** load snippets for basic variables, multiple declarations, character literals, and a deliberate syntax-error example.
- **Editor helpers:** line numbers, line count, tab indentation and clear-editor action.
- **Lexical analysis:** token classes, source positions, unknown-symbol reporting and token distribution.
- **Syntax analysis:** validates simple initialized declarations.
- **AST visualization:** displays declaration nodes and their datatype, identifier and value.
- **Symbol table:** presents identifier, datatype, initial value and global scope.
- **Learning guide:** explains the four implemented stages and states the supported grammar and limitations.

## Supported grammar

The parser currently accepts declarations in this form:

```c
int count = 42;
float temperature = 23.5;
char grade = 'A';
```

Each declaration requires a supported datatype keyword, identifier, assignment operator, one literal or identifier initializer, and a semicolon.

## Current limitations

CompilerCraft is an educational subset, not a complete C compiler. It does not yet implement expression parsing or operator precedence, declarations without initializers, functions, nested scopes, semantic type checking, runtime execution, intermediate-code generation, optimization, or machine-code generation. The pipeline visualizes the phases that are implemented; it does not imply those future phases are already functional.

## Requirements

- Python 3.10 or newer
- pip

## Run locally (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

## Run locally (Linux / macOS)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000.

## Run tests

```bash
python -m pip install pytest
python -m pytest -q
```

## Production

The repository includes a `Procfile` for Gunicorn-based hosting. Configure the service to run:

```bash
gunicorn app:app --bind 0.0.0.0:$PORT
```

The included GitHub Actions workflow runs the test suite on pushes and pull requests targeting `main`.

## Project structure

```text
.
├── app.py
├── compiler/
│   ├── lexer.py
│   ├── parser.py
│   └── symbol_table.py
├── templates/
├── static/
│   ├── css/
│   └── js/
├── tests/
├── requirements.txt
└── README.md
```

## License

Add a license file before redistributing this project.
