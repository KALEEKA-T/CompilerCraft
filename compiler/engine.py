"""Small, safe educational compiler pipeline for the CompilerCraft language subset."""
from dataclasses import dataclass


class CompileError(Exception):
    pass


class Lexer:
    KEYWORDS = {"int", "float", "double", "char", "string", "bool", "print", "true", "false", "if", "else", "while"}
    TWO_CHAR = {"==", "!=", "<=", ">=", "&&", "||"}
    ONE_CHAR = set("+-*/%<>=;(),{}")

    def scan(self, source):
        tokens, i, line, col = [], 0, 1, 1
        while i < len(source):
            ch = source[i]
            if ch in " \t\r":
                i += 1; col += 1; continue
            if ch == "\n":
                i += 1; line += 1; col = 1; continue
            if source.startswith("//", i):
                while i < len(source) and source[i] != "\n":
                    i += 1; col += 1
                continue
            start_line, start_col = line, col
            if ch.isalpha() or ch == "_":
                start = i
                while i < len(source) and (source[i].isalnum() or source[i] == "_"):
                    i += 1; col += 1
                value = source[start:i]
                kind = "KEYWORD" if value in self.KEYWORDS else "IDENTIFIER"
            elif ch.isdigit():
                start = i
                while i < len(source) and source[i].isdigit():
                    i += 1; col += 1
                kind = "INTEGER"
                if i < len(source) and source[i] == ".":
                    i += 1; col += 1
                    if i >= len(source) or not source[i].isdigit():
                        raise CompileError(f"Line {line}, column {col}: malformed number")
                    while i < len(source) and source[i].isdigit():
                        i += 1; col += 1
                    kind = "FLOAT"
                value = source[start:i]
            elif ch in "'\"":
                quote = ch; i += 1; col += 1; chars = []
                while i < len(source) and source[i] != quote and source[i] != "\n":
                    if source[i] == "\\" and i + 1 < len(source):
                        i += 1; col += 1
                        chars.append({"n":"\n","t":"\t"}.get(source[i], source[i]))
                    else:
                        chars.append(source[i])
                    i += 1; col += 1
                if i >= len(source) or source[i] != quote:
                    raise CompileError(f"Line {start_line}, column {start_col}: unterminated literal")
                i += 1; col += 1
                value = "".join(chars)
                if quote == "'" and len(value) != 1:
                    raise CompileError(f"Line {start_line}, column {start_col}: character literal must contain one character")
                kind = "STRING" if quote == '"' else "CHAR"
            else:
                pair = source[i:i+2]
                if pair in self.TWO_CHAR:
                    value, kind = pair, "OPERATOR"; i += 2; col += 2
                elif ch in self.ONE_CHAR:
                    value, kind = ch, ("DELIMITER" if ch in ";()," else "OPERATOR")
                    i += 1; col += 1
                else:
                    raise CompileError(f"Line {line}, column {col}: unknown symbol {ch!r}")
            tokens.append({"token": value, "type": kind, "line": start_line, "column": start_col})
        tokens.append({"token":"<EOF>","type":"EOF","line":line,"column":col})
        return tokens


class Parser:
    PRECEDENCE = {"||":1, "&&":2, "==":3, "!=":3, "<":4, "<=":4, ">":4, ">=":4,
                  "+":5, "-":5, "*":6, "/":6, "%":6}

    def __init__(self, tokens):
        self.tokens, self.pos = tokens, 0

    def peek(self):
        return self.tokens[self.pos]

    def take(self):
        token = self.peek(); self.pos += 1; return token

    def expect(self, value=None, kind=None):
        token = self.peek()
        if (value is not None and token["token"] != value) or (kind is not None and token["type"] != kind):
            expected = value if value is not None else kind
            raise CompileError(f"Line {token['line']}, column {token['column']}: expected {expected}, found {token['token']!r}")
        return self.take()

    def parse(self):
        body = []
        while self.peek()["type"] != "EOF":
            body.append(self.statement())
        return {"type":"Program", "body":body}

    def statement(self):
        if self.peek()["token"] in {"int","float","double","char","string","bool"}:
            dtype = self.take()["token"]
            name = self.expect(kind="IDENTIFIER")["token"]
            self.expect("=")
            value = self.expression()
            self.expect(";")
            return {"type":"Declaration","datatype":dtype,"name":name,"value":value}
        if self.peek()["token"] == "print":
            self.take(); self.expect("("); value = self.expression(); self.expect(")"); self.expect(";")
            return {"type":"Print","value":value}
        if self.peek()["token"] == "if":
            self.take(); self.expect("("); condition = self.expression(); self.expect(")")
            consequent = self.block()
            alternate = []
            if self.peek()["token"] == "else":
                self.take()
                alternate = self.block()
            return {"type":"If","condition":condition,"then":consequent,"else":alternate}
        if self.peek()["token"] == "while":
            self.take(); self.expect("("); condition = self.expression(); self.expect(")")
            return {"type":"While","condition":condition,"body":self.block()}
        if self.peek()["type"] == "IDENTIFIER":
            name = self.take()["token"]; self.expect("="); value = self.expression(); self.expect(";")
            return {"type":"Assignment","name":name,"value":value}
        token = self.peek()
        raise CompileError(f"Line {token['line']}, column {token['column']}: expected declaration, assignment or print statement")

    def block(self):
        self.expect("{")
        body = []
        while self.peek()["token"] != "}":
            if self.peek()["type"] == "EOF":
                token = self.peek()
                raise CompileError(f"Line {token['line']}, column {token['column']}: unterminated block")
            body.append(self.statement())
        self.expect("}")
        return body

    def expression(self, min_prec=1):
        left = self.primary()
        while self.peek()["type"] == "OPERATOR" and self.peek()["token"] in self.PRECEDENCE:
            op = self.peek()["token"]; prec = self.PRECEDENCE[op]
            if prec < min_prec: break
            self.take()
            right = self.expression(prec + 1)
            left = {"type":"Binary","op":op,"left":left,"right":right}
        return left

    def primary(self):
        token = self.peek()
        if token["token"] in {"-","+"}:
            op = self.take()["token"]
            return {"type":"Unary","op":op,"value":self.primary()}
        if token["token"] == "(":
            self.take(); node = self.expression(); self.expect(")"); return node
        if token["token"] in {"true", "false"}:
            self.take()
            return {"type":"Literal","value":token["token"] == "true","raw":token["token"]}
        if token["type"] in {"INTEGER","FLOAT","STRING","CHAR"}:
            self.take()
            value = token["token"]
            if token["type"] == "INTEGER": value = int(value)
            elif token["type"] == "FLOAT": value = float(value)
            return {"type":"Literal","value":value,"raw":token["token"]}
        if token["type"] == "IDENTIFIER":
            return {"type":"Identifier","name":self.take()["token"]}
        raise CompileError(f"Line {token['line']}, column {token['column']}: expected expression, found {token['token']!r}")


def _evaluate(node, env):
    kind = node["type"]
    if kind == "Literal": return node["value"]
    if kind == "Identifier":
        if node["name"] not in env: raise CompileError(f"Undefined variable '{node['name']}'")
        return env[node["name"]]
    if kind == "Unary":
        value = _evaluate(node["value"], env)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise CompileError("Runtime error: unary signs require a numeric value")
        return value if node["op"] == "+" else -value
    if kind == "Binary":
        op = node["op"]
        a = _evaluate(node["left"], env)
        if op == "&&" and not bool(a): return False
        if op == "||" and bool(a): return True
        b = _evaluate(node["right"], env)
        ops = {"+":lambda:a+b, "-":lambda:a-b, "*":lambda:a*b, "/":lambda:a/b,
               "%":lambda:a%b, "==":lambda:a==b, "!=":lambda:a!=b, "<":lambda:a<b,
               "<=":lambda:a<=b, ">":lambda:a>b, ">=":lambda:a>=b,
               "&&":lambda:bool(a) and bool(b), "||":lambda:bool(a) or bool(b)}
        if op in {"+","-","*","/","%"} and (isinstance(a, bool) or isinstance(b, bool) or not isinstance(a, (int, float)) or not isinstance(b, (int, float))):
            raise CompileError(f"Runtime error: operator {op} requires numeric operands")
        if op in {"/","%"} and b == 0: raise CompileError("Runtime error: division by zero")
        try: return ops[op]()
        except (TypeError, ValueError) as exc: raise CompileError(f"Runtime error: incompatible operands for {op}") from exc
    raise CompileError(f"Unsupported expression node: {kind}")


def _expression_text(node):
    if node["type"] == "Literal": return repr(node["value"])
    if node["type"] == "Identifier": return node["name"]
    if node["type"] == "Unary": return node["op"] + _expression_text(node["value"])
    return f"({_expression_text(node['left'])} {node['op']} {_expression_text(node['right'])})"


def _validate_type(datatype, value, name):
    valid = {
        "int": lambda v: (isinstance(v, int) and not isinstance(v, bool)) or (isinstance(v, float) and v.is_integer()),
        "float": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
        "double": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
        "char": lambda v: isinstance(v, str) and len(v) == 1,
        "string": lambda v: isinstance(v, str),
        "bool": lambda v: isinstance(v, bool),
    }[datatype]
    if not valid(value):
        raise CompileError(f"Type error: value assigned to '{name}' is incompatible with {datatype}")


def compile_source(source):
    if not isinstance(source, str):
        raise CompileError("Source code must be text")
    tokens = Lexer().scan(source)
    ast = Parser(tokens).parse()
    env, symbols, output, tac = {}, [], [], []
    temp_counter = [0]

    def emit_expr(node):
        if node["type"] in {"Literal","Identifier"}: return _expression_text(node)
        if node["type"] == "Unary":
            arg = emit_expr(node["value"]); temp_counter[0] += 1; temp = f"t{temp_counter[0]}"
            tac.append(f"{temp} = {node['op']}{arg}"); return temp
        left, right = emit_expr(node["left"]), emit_expr(node["right"])
        temp_counter[0] += 1; temp = f"t{temp_counter[0]}"
        tac.append(f"{temp} = {left} {node['op']} {right}")
        return temp

    def execute_statements(statements, loop_depth=0):
        for stmt in statements:
            kind = stmt["type"]
            if kind == "Declaration":
                name = stmt["name"]
                if name in env: raise CompileError(f"Semantic error: '{name}' is already declared")
                value = _evaluate(stmt["value"], env)
                _validate_type(stmt["datatype"], value, name)
                env[name] = value
                symbols.append({"identifier":name,"datatype":stmt["datatype"],"value":value,"scope":"Global"})
                result = emit_expr(stmt["value"]); tac.append(f"{name} = {result}")
            elif kind == "Assignment":
                name = stmt["name"]
                if name not in env: raise CompileError(f"Semantic error: '{name}' is not declared")
                value = _evaluate(stmt["value"], env)
                declared_type = next(item["datatype"] for item in symbols if item["identifier"] == name)
                _validate_type(declared_type, value, name)
                env[name] = value
                for item in symbols:
                    if item["identifier"] == name: item["value"] = value
                result = emit_expr(stmt["value"]); tac.append(f"{name} = {result}")
            elif kind == "Print":
                value = _evaluate(stmt["value"], env)
                output.append(str(int(value) if isinstance(value, float) and value.is_integer() else value))
                result = emit_expr(stmt["value"]); tac.append(f"PRINT {result}")
            elif kind == "If":
                condition = _evaluate(stmt["condition"], env)
                if not isinstance(condition, bool):
                    raise CompileError("Runtime error: if condition must be bool")
                tac.append(f"BRANCH_IF_FALSE {_expression_text(stmt['condition'])}")
                execute_statements(stmt["then"] if condition else stmt["else"], loop_depth)
            elif kind == "While":
                if loop_depth >= 32:
                    raise CompileError("Runtime error: maximum nested loop depth exceeded")
                iterations = 0
                while True:
                    condition = _evaluate(stmt["condition"], env)
                    if not isinstance(condition, bool):
                        raise CompileError("Runtime error: while condition must be bool")
                    if not condition: break
                    iterations += 1
                    if iterations > 1000:
                        raise CompileError("Runtime error: loop exceeded 1000 iterations")
                    tac.append(f"LOOP_TEST {_expression_text(stmt['condition'])}")
                    execute_statements(stmt["body"], loop_depth + 1)
                tac.append("LOOP_END")

    execute_statements(ast["body"])

    optimized = []
    for line in tac:
        parts = line.split(" = ", 1)
        if len(parts) == 2:
            rhs = parts[1]
            # Constant folding is deliberately conservative and never evaluates arbitrary source.
            import re
            m = re.fullmatch(r"(-?\d+(?:\.\d+)?) ([+*\-/]) (-?\d+(?:\.\d+)?)", rhs)
            if m and not (m.group(2) == "/" and float(m.group(3)) == 0):
                a, op, b = float(m.group(1)), m.group(2), float(m.group(3))
                val = {"+":lambda:a+b,"-":lambda:a-b,"*":lambda:a*b,"/":lambda:a/b}[op]()
                rhs = str(int(val) if val.is_integer() else val)
                line = parts[0] + " = " + rhs
        optimized.append(line)

    bytecode = []
    for name, value in env.items():
        bytecode.extend([f"PUSH {value!r}", f"STORE {name}"])
    for item in output:
        bytecode.extend([f"PUSH {item!r}", "PRINT"])
    return {
        "success":True, "tokens":tokens[:-1], "ast":ast, "symbols":symbols,
        "environment":env, "output":output, "tac":tac, "optimized_tac":optimized,
        "bytecode":bytecode,
        "metrics":{"tokens":len(tokens)-1,"statements":len(ast["body"]),"symbols":len(symbols),
                   "tac_instructions":len(tac),"optimized_instructions":len(optimized)}
    }
