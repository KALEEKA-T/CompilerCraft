from compiler.lexer import lexical_analyzer
from compiler.parser import Parser
from compiler.symbol_table import SymbolTable
from app import app


def test_lexer_tracks_token_types_and_positions():
    tokens = lexical_analyzer("int count = 12;")
    assert [token["type"] for token in tokens] == [
        "KEYWORD", "IDENTIFIER", "ASSIGNMENT_OPERATOR", "INTEGER", "DELIMITER"
    ]
    assert tokens[0]["line"] == 1
    assert tokens[1]["column"] == 5


def test_lexer_marks_unknown_symbols():
    tokens = lexical_analyzer("int value = 2 @;")
    unknown = [token for token in tokens if token["type"] == "UNKNOWN"]
    assert len(unknown) == 1
    assert "Unknown symbol" in unknown[0]["error"]


def test_parser_accepts_simple_declaration():
    result = Parser(lexical_analyzer("int count = 12;")).parse()
    assert result["success"] is True
    assert result["ast"] == [{
        "node": "Declaration",
        "datatype": "int",
        "identifier": "count",
        "value": "12",
    }]


def test_parser_rejects_missing_semicolon():
    result = Parser(lexical_analyzer("int count = 12")).parse()
    assert result["success"] is False
    assert "Expected" in result["message"]


def test_symbol_table_contains_parsed_declaration():
    parsed = Parser(lexical_analyzer("float price = 4.5;")).parse()
    symbols = SymbolTable(parsed["ast"]).generate()
    assert symbols == [{
        "identifier": "price",
        "datatype": "float",
        "value": "4.5",
        "scope": "Global",
    }]


def test_homepage_and_tool_routes_render():
    app.config.update(TESTING=True)
    client = app.test_client()
    assert client.get("/").status_code == 200
    assert client.get("/dashboard").status_code == 200
    assert client.get("/parser").status_code == 200
    assert client.get("/symbol-table").status_code == 200


def test_dashboard_post_returns_compiler_pipeline_views():
    app.config.update(TESTING=True)
    response = app.test_client().post(
        "/dashboard", data={"code": "int x = 1; float price = 4.5;"}
    )
    assert response.status_code == 200
    assert b"Compiler output" in response.data
    assert b"TOKEN DISTRIBUTION" in response.data
    assert b"ABSTRACT SYNTAX TREE" in response.data
    assert b"GLOBAL SCOPE" in response.data


def test_practical_example_declarations_parse_together():
    code = "int apples = 12;\nint oranges = 8;\nfloat total = 20.0;"
    result = Parser(lexical_analyzer(code)).parse()
    assert result["success"] is True
    assert len(result["ast"]) == 3
    assert len(SymbolTable(result["ast"]).generate()) == 3
