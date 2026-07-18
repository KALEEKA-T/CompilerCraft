from flask import Flask, render_template, request

from compiler.lexer import lexical_analyzer

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    tokens = []

    code = ""

    if request.method == "POST":

        code = request.form["code"]

        tokens = lexical_analyzer(code)

    return render_template(
        "dashboard.html",
        tokens=tokens,
        code=code
    )


if __name__ == "__main__":
    app.run(debug=True)