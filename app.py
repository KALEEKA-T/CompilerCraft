from flask import Flask, render_template, request

from compiler.lexer import lexical_analyzer
from compiler.parser import Parser
from compiler.symbol_table import SymbolTable

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


# -----------------------------
# Lexer
# -----------------------------
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    code = ""
    tokens = []
    stats = {}

    if request.method == "POST":

        code = request.form["code"]

        tokens = lexical_analyzer(code)

        for token in tokens:

            token_type = token["type"]

            stats[token_type] = stats.get(token_type, 0) + 1

    return render_template(
        "dashboard.html",
        code=code,
        tokens=tokens,
        stats=stats
    )


# -----------------------------
# Parser
# -----------------------------
@app.route("/parser", methods=["GET", "POST"])
def parser():

    code = ""
    result = None
    ast = []

    if request.method == "POST":

        code = request.form["code"]

        tokens = lexical_analyzer(code)

        parser = Parser(tokens)

        output = parser.parse()

        result = output["message"]

        ast = output["ast"]

    return render_template(
        "parser.html",
        code=code,
        result=result,
        ast=ast
    )


# -----------------------------
# Symbol Table
# -----------------------------
@app.route("/symbol-table", methods=["GET", "POST"])
def symbol_table():

    code = ""
    symbols = []

    if request.method == "POST":

        code = request.form["code"]

        tokens = lexical_analyzer(code)

        parser = Parser(tokens)

        output = parser.parse()

        if output["success"]:

            table = SymbolTable(output["ast"])

            symbols = table.generate()

    return render_template(
        "symbol_table.html",
        code=code,
        symbols=symbols
    )


if __name__ == "__main__":
    app.run(debug=True)