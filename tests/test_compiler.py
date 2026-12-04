import pytest

from app import app
from compiler.engine import CompileError, compile_source


def test_complete_pipeline_compiles_and_runs_arithmetic():
    result = compile_source("int a = 6; int b = 7; int area = a * b / 2; print(area);")
    assert result["success"] is True
    assert result["output"] == ["21"]
    assert result["environment"]["area"] == 21
    assert result["metrics"]["statements"] == 4
    assert result["symbols"][0]["identifier"] == "a"
    assert result["tac"]
    assert result["bytecode"]


def test_parser_respects_operator_precedence_and_parentheses():
    result = compile_source("int answer = (2 + 3) * 4; print(answer);")
    assert result["output"] == ["20"]


def test_assignment_updates_existing_variable():
    result = compile_source("int score = 10; score = score + 5; print(score);")
    assert result["output"] == ["15"]
    assert result["environment"]["score"] == 15


def test_string_and_character_literals():
    result = compile_source('string greeting = "hello"; char grade = \'A\'; print(greeting); print(grade);')
    assert result["output"] == ["hello", "A"]


def test_semantic_error_for_undeclared_variable():
    with pytest.raises(CompileError, match="not declared"):
        compile_source("score = 5;")


def test_semantic_error_for_duplicate_declaration():
    with pytest.raises(CompileError, match="already declared"):
        compile_source("int score = 1; int score = 2;")


def test_syntax_error_for_missing_semicolon():
    with pytest.raises(CompileError, match="expected"):
        compile_source("int score = 10")


def test_runtime_error_for_division_by_zero():
    with pytest.raises(CompileError, match="division by zero"):
        compile_source("int result = 10 / 0;")


def test_lexer_reports_unknown_character_with_position():
    with pytest.raises(CompileError, match="unknown symbol"):
        compile_source("int x = 2 @;")


def test_api_compile_success_and_failure():
    app.config.update(TESTING=True)
    client = app.test_client()
    ok = client.post("/api/compile", json={"code":"int x = 2 + 3; print(x);"})
    assert ok.status_code == 200
    assert ok.get_json()["output"] == ["5"]
    bad = client.post("/api/compile", json={"code":"int x = ;"})
    assert bad.status_code == 400
    assert "error" in bad.get_json()


def test_all_workspace_routes_are_available():
    app.config.update(TESTING=True)
    client = app.test_client()
    for path in ["/", "/studio", "/dashboard", "/parser", "/symbol-table",
                 "/runtime", "/three-address-code", "/optimization",
                 "/code-generation", "/practice", "/health", "/api/examples"]:
        assert client.get(path).status_code in (200, 302)


def test_empty_source_is_rejected():
    app.config.update(TESTING=True)
    response = app.test_client().post("/api/compile", json={"code":"  "})
    assert response.status_code == 400
