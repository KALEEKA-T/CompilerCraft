import os

from flask import Flask, render_template, request

from compiler.lexer import lexical_analyzer
from compiler.parser import Parser
from compiler.symbol_table import SymbolTable

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    code = ""
    tokens = []
    stats = {}
    parse_result = None
    ast = []
    symbols = []

    if request.method == "POST":
        code = request.form.get("code", "")
        tokens = lexical_analyzer(code)
        for token in tokens:
            token_type = token["type"]
            stats[token_type] = stats.get(token_type, 0) + 1

        parsed = Parser(tokens).parse()
        parse_result = parsed["message"]
        if parsed["success"]:
            ast = parsed["ast"]
            symbols = SymbolTable(ast).generate()

    return render_template(
        "dashboard.html",
        code=code,
        tokens=tokens,
        stats=stats,
        parse_result=parse_result,
        ast=ast,
        symbols=symbols,
    )


@app.route("/parser", methods=["GET", "POST"])
def parser():
    code = ""
    result = None
    ast = []

    if request.method == "POST":
        code = request.form.get("code", "")
        output = Parser(lexical_analyzer(code)).parse()
        result = output["message"]
        ast = output["ast"]

    return render_template("parser.html", code=code, result=result, ast=ast)


@app.route("/symbol-table", methods=["GET", "POST"])
def symbol_table():
    code = ""
    symbols = []
    result = None

    if request.method == "POST":
        code = request.form.get("code", "")
        output = Parser(lexical_analyzer(code)).parse()
        result = output["message"]
        if output["success"]:
            symbols = SymbolTable(output["ast"]).generate()

    return render_template(
        "symbol_table.html", code=code, symbols=symbols, result=result
    )


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=int(os.environ.get("PORT", "5000")),
        debug=os.environ.get("FLASK_DEBUG", "0") == "1",
    )
