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



def test_boolean_literals_and_logical_expressions():
    result = compile_source("bool enabled = true; bool allowed = enabled && false; print(allowed);")
    assert result["environment"]["enabled"] is True
    assert result["output"] == ["False"]


def test_declaration_rejects_incompatible_types():
    with pytest.raises(CompileError, match="Type error"):
        compile_source('int count = "many";')


def test_assignment_rejects_incompatible_types():
    with pytest.raises(CompileError, match="Type error"):
        compile_source('int count = 1; count = "two";')


def test_boolean_is_not_accepted_as_integer():
    with pytest.raises(CompileError, match="Type error"):
        compile_source("int count = true;")


def test_logical_operators_short_circuit():
    result = compile_source("bool safe = false && (1 / 0 > 0); print(safe);")
    assert result["output"] == ["False"]


def test_non_numeric_arithmetic_has_language_error():
    with pytest.raises(CompileError, match="numeric operands"):
        compile_source('string label = "x"; int result = label * 2;')


def test_assignment_updates_symbol_table_value():
    result = compile_source("int score = 2; score = 9; print(score);")
    assert result["symbols"][0]["value"] == 9


def test_if_else_executes_only_selected_branch():
    result = compile_source("int value = 0; if (true) { value = 7; } else { value = 9; } print(value);")
    assert result["output"] == ["7"]
    assert result["environment"]["value"] == 7


def test_while_loop_repeats_until_condition_is_false():
    result = compile_source("int count = 0; while (count < 3) { count = count + 1; } print(count);")
    assert result["output"] == ["3"]
    assert result["environment"]["count"] == 3


def test_control_flow_requires_boolean_condition():
    with pytest.raises(CompileError, match="condition must be bool"):
        compile_source("if (1) { print(1); }")


def test_while_loop_has_execution_limit():
    with pytest.raises(CompileError, match="1000 iterations"):
        compile_source("while (true) { print(1); }")


# Lexical scope and function regression coverage

def test_nested_block_has_lexical_scope_and_allows_shadowing():
    result = compile_source("int value = 1; { int value = 2; print(value); } print(value);")
    assert result["output"] == ["2", "1"]
    assert [item["depth"] for item in result["symbols"]] == [0, 1]


def test_block_local_does_not_escape_its_scope():
    with pytest.raises(CompileError, match="not declared"):
        compile_source("{ int hidden = 3; } print(hidden);")


def test_same_scope_duplicate_still_fails_but_nested_shadowing_is_valid():
    with pytest.raises(CompileError, match="already declared"):
        compile_source("int x = 1; int x = 2;")
    result = compile_source("int x = 1; { int x = 2; } print(x);")
    assert result["output"] == ["1"]


def test_assignment_inside_block_updates_nearest_visible_binding():
    result = compile_source("int x = 1; { x = 4; } print(x);")
    assert result["output"] == ["4"]


def test_function_with_typed_parameters_and_return_value():
    result = compile_source("int add(int a, int b) { return a + b; } int total = add(4, 5); print(total);")
    assert result["output"] == ["9"]
    assert result["environment"]["total"] == 9
    assert result["metrics"]["functions"] == 1


def test_function_parameters_are_local_to_each_call():
    result = compile_source("int twice(int n) { return n * 2; } int a = twice(3); int b = twice(7); print(a); print(b);")
    assert result["output"] == ["6", "14"]


def test_function_cannot_read_callers_local_variables():
    with pytest.raises(CompileError, match="not declared"):
        compile_source("int read() { return secret; } int caller() { int secret = 8; return read(); } int result = caller();")


def test_function_argument_count_is_checked():
    with pytest.raises(CompileError, match="expects 2 argument"):
        compile_source("int add(int a, int b) { return a + b; } int x = add(1);")


def test_function_argument_types_are_checked():
    with pytest.raises(CompileError, match="Type error"):
        compile_source('int identity(int value) { return value; } int x = identity("bad");')


def test_function_return_type_is_checked():
    with pytest.raises(CompileError, match="Type error"):
        compile_source('int invalid() { return "text"; } int x = invalid();')


def test_function_must_return_a_value():
    with pytest.raises(CompileError, match="without returning"):
        compile_source("int missing() { int x = 1; } int y = missing();")


def test_duplicate_function_definition_is_rejected():
    with pytest.raises(CompileError, match="already defined"):
        compile_source("int same() { return 1; } int same() { return 2; }")


def test_return_outside_function_is_rejected():
    with pytest.raises(CompileError, match="only valid inside"):
        compile_source("return 4;")


def test_recursive_function_calls_are_supported():
    result = compile_source("int factorial(int n) { if (n == 0) { return 1; } return n * factorial(n - 1); } int answer = factorial(5); print(answer);")
    assert result["output"] == ["120"]


def test_ir_contains_control_flow_labels_and_basic_blocks():
    result = compile_source("int x = 0; while (x < 2) { x = x + 1; }")
    assert any(line.startswith("LABEL LOOP") for line in result["tac"])
    assert any("IF_FALSE" in line for line in result["tac"])
    assert result["basic_blocks"]


def test_ir_lowers_function_calls_and_returns():
    result = compile_source("int inc(int n) { return n + 1; } int x = inc(2);")
    assert any("FUNCTION inc" in line for line in result["tac"])
    assert any("CALL inc" in line for line in result["tac"])
    assert any(line.startswith("RETURN") for line in result["tac"])


def test_optimization_folds_literal_arithmetic_in_ir():
    result = compile_source("int x = 2 + 3;")
    assert any("= 5" in line for line in result["optimized_tac"])


def test_empty_function_parameter_list_is_supported():
    result = compile_source("int answer() { return 42; } int x = answer(); print(x);")
    assert result["output"] == ["42"]


def test_function_can_use_global_but_not_caller_local_scope():
    result = compile_source("int globalValue = 5; int readGlobal() { return globalValue; } int x = readGlobal(); print(x);")
    assert result["output"] == ["5"]


def test_function_call_depth_is_bounded():
    # The direct recursive call eventually hits the deterministic interpreter guard.
    with pytest.raises(CompileError, match="call depth"):
        compile_source("int recurse(int n) { return recurse(n + 1); } int x = recurse(0);")


def test_function_parameters_and_locals_appear_in_symbol_table():
    result = compile_source("int sum(int a, int b) { int total = a + b; return total; } int answer = sum(2, 3);")
    names = [item["identifier"] for item in result["symbols"]]
    assert "a" in names and "b" in names and "total" in names
    assert any(item["scope"] == "function:sum" for item in result["symbols"])


def test_function_print_output_is_included_in_program_output():
    result = compile_source("int show(int value) { print(value); return value; } int answer = show(8);")
    assert result["output"] == ["8"]


def test_logical_ir_uses_short_circuit_branches():
    result = compile_source("bool left = false; bool right = left && (1 / 0 > 0);")
    assert any("IF_FALSE" in line for line in result["tac"])
    assert any(line.startswith("LABEL BOOL") for line in result["tac"])


def test_function_parameter_bindings_are_visible_in_ir():
    result = compile_source("int inc(int value) { return value + 1; } int answer = inc(4);")
    assert any(line.startswith("PARAM_BIND value") for line in result["tac"])


def test_empty_return_is_rejected_during_parsing():
    with pytest.raises(CompileError, match="return requires a value"):
        compile_source("int invalid() { return; }")
