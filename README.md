# CompilerCraft

CompilerCraft is a Flask-based learning application that demonstrates foundational compiler phases for a small, C-like declaration language.

## Implemented features

- **Lexical analysis:** tokenizes keywords, identifiers, numeric and string literals, operators, delimiters, whitespace, and unknown symbols. Token output includes line and column information.
- **Syntax analysis:** parses simple variable declarations of the form `type identifier = value;`.
- **AST output:** displays parsed declaration nodes.
- **Symbol table:** lists declared identifiers, data types, initial values, and the current global-scope label.
- **Web interface:** separate pages for the lexer, parser, and symbol table.

> Scope note: this is an educational subset, not a complete C compiler. Control-flow statements, expression precedence, nested scopes, semantic type checking, intermediate-code generation, optimization, and machine-code generation are not implemented yet.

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

Install dependencies and run with a production WSGI server, for example:

```bash
gunicorn app:app
```

Set the hosting platform's port and other environment variables as required. Do not expose Flask's development server or interactive debugger in production.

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
├── tests/
├── requirements.txt
└── README.md
```

## Current limitations

The parser currently accepts declarations with a single literal or identifier as the initializer. The lexer recognizes a broader set of tokens than the parser currently consumes. Unknown symbols are reported by the lexer; parser error reporting is intentionally basic.

## License

Add a license file before redistributing this project.
