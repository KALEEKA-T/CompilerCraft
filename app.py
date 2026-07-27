from flask import Flask, render_template, request

from compiler.lexer import lexical_analyzer

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    code = ""
    tokens = []
    stats = {}

    if request.method == "POST":

        code = request.form["code"]

        tokens = lexical_analyzer(code)

        # Generate statistics
        for token in tokens:

            token_type = token["type"]

            if token_type in stats:
                stats[token_type] += 1
            else:
                stats[token_type] = 1

    return render_template(
        "dashboard.html",
        code=code,
        tokens=tokens,
        stats=stats
    )


if __name__ == "__main__":
    app.run(debug=True)