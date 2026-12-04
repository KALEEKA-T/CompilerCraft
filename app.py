import os
from flask import Flask, jsonify, redirect, render_template, request, url_for
from compiler.engine import CompileError, compile_source

app = Flask(__name__)
EXAMPLES = {
    "basics": "int apples = 12;\nint oranges = 8;\nint total = apples + oranges;\nprint(total);",
    "expressions": "int base = 6;\nint height = 7;\nint area = base * height / 2;\nprint(area);",
    "assignment": "int score = 10;\nscore = score + 5;\nprint(score);",
    "strings": 'string greeting = "Hello, CompilerCraft!";\nchar grade = \'A\';\nprint(greeting);\nprint(grade);',
    "error": "int value = 4\nprint(value);"
}

@app.get("/")
def home():
    return render_template("index.html")

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if request.method == "POST":
        return redirect(url_for("studio", code=request.form.get("code", "")))
    return redirect(url_for("studio"))

@app.get("/studio")
def studio():
    return render_template("dashboard.html", initial_code=request.args.get("code", ""))

@app.post("/api/compile")
def api_compile():
    payload = request.get_json(silent=True) or request.form
    source = payload.get("code", "")
    if not isinstance(source, str) or not source.strip():
        return jsonify({"success":False,"error":"Enter a program before compiling."}), 400
    if len(source) > 20000:
        return jsonify({"success":False,"error":"Source is too long (maximum 20,000 characters)."}), 413
    try:
        return jsonify(compile_source(source))
    except CompileError as exc:
        return jsonify({"success":False,"error":str(exc)}), 400
    except Exception:
        app.logger.exception("Unexpected compiler failure")
        return jsonify({"success":False,"error":"An unexpected compiler error occurred."}), 500

@app.get("/api/examples")
def examples():
    return jsonify(EXAMPLES)

@app.get("/health")
def health():
    return jsonify({"status":"ok","service":"CompilerCraft"})

# Backward-compatible links: all modules now use the same integrated workspace.
@app.route("/parser", methods=["GET", "POST"])
@app.route("/symbol-table", methods=["GET", "POST"])
@app.route("/runtime", methods=["GET", "POST"])
@app.route("/three-address-code", methods=["GET", "POST"])
@app.route("/optimization", methods=["GET", "POST"])
@app.route("/code-generation", methods=["GET", "POST"])
@app.route("/practice", methods=["GET", "POST"])
def legacy_module():
    code = request.form.get("code", "")
    return redirect(url_for("studio", code=code))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")),
            debug=os.environ.get("FLASK_DEBUG", "0") == "1")
