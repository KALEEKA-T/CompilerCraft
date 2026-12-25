"""Educational compiler pipeline with lexical scopes, functions and explicit IR."""
from dataclasses import dataclass
import math
import re


class CompileError(Exception):
    """A user-facing lexical, syntax, semantic or runtime compiler error."""


class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value


TYPES = {"int", "float", "double", "char", "string", "bool"}


class Lexer:
    KEYWORDS = TYPES | {"print", "true", "false", "if", "else", "while", "return"}
    TWO_CHAR = {"==", "!=", "<=", ">=", "&&", "||"}
    ONE_CHAR = set("+-*/%<>=;(),{}")

    def scan(self, source):
        if not isinstance(source, str):
            raise CompileError("Source code must be text")
        tokens, i, line, col = [], 0, 1, 1
        while i < len(source):
            ch = source[i]
            if ch in " \t\r":
                i += 1
                col += 1
                continue
            if ch == "\n":
                i += 1
                line += 1
                col = 1
                continue
            if source.startswith("//", i):
                while i < len(source) and source[i] != "\n":
                    i += 1
                    col += 1
                continue
            start_line, start_col = line, col
            if ch.isalpha() or ch == "_":
                start = i
                while i < len(source) and (source[i].isalnum() or source[i] == "_"):
                    i += 1
                    col += 1
                value = source[start:i]
                kind = "KEYWORD" if value in self.KEYWORDS else "IDENTIFIER"
            elif ch.isdigit():
                start = i
                while i < len(source) and source[i].isdigit():
                    i += 1
                    col += 1
                kind = "INTEGER"
                if i < len(source) and source[i] == ".":
                    i += 1
                    col += 1
                    if i >= len(source) or not source[i].isdigit():
                        raise CompileError(f"Line {line}, column {col}: malformed number")
                    while i < len(source) and source[i].isdigit():
                        i += 1
                        col += 1
                    kind = "FLOAT"
                value = source[start:i]
            elif ch == "'" or ch == '"' :
                quote = ch
                i += 1
                col += 1
                chars = []
                while i < len(source) and source[i] != quote and source[i] != "\n":
                    if source[i] == "\\" and i + 1 < len(source):
                        i += 1
                        col += 1
                        chars.append({"n": "\n", "t": "\t"}.get(source[i], source[i]))
                    else:
                        chars.append(source[i])
                    i += 1
                    col += 1
                if i >= len(source) or source[i] != quote:
                    raise CompileError(f"Line {start_line}, column {start_col}: unterminated literal")
                i += 1
                col += 1
                value = "".join(chars)
                if quote == "'" and len(value) != 1:
                    raise CompileError(f"Line {start_line}, column {start_col}: character literal must contain one character")
                kind = "STRING" if quote == '"' else "CHAR"
            else:
                pair = source[i:i + 2]
                if pair in self.TWO_CHAR:
                    value, kind = pair, "OPERATOR"
                    i += 2
                    col += 2
                elif ch in self.ONE_CHAR:
                    value = ch
                    kind = "DELIMITER" if ch in ";(),{}" else "OPERATOR"
                    i += 1
                    col += 1
                else:
                    raise CompileError(f"Line {line}, column {col}: unknown symbol {ch!r}")
            tokens.append({"token": value, "type": kind, "line": start_line, "column": start_col})
        tokens.append({"token": "<EOF>", "type": "EOF", "line": line, "column": col})
        return tokens


class Parser:
    PRECEDENCE = {"||": 1, "&&": 2, "==": 3, "!=": 3, "<": 4, "<=": 4, ">": 4, ">=": 4,
                  "+": 5, "-": 5, "*": 6, "/": 6, "%": 6}

    def __init__(self, tokens):
        self.tokens, self.pos = tokens, 0

    def peek(self):
        return self.tokens[self.pos]

    def take(self):
        token = self.peek()
        self.pos += 1
        return token

    def expect(self, value=None, kind=None):
        token = self.peek()
        if (value is not None and token["token"] != value) or (kind is not None and token["type"] != kind):
            expected = value if value is not None else kind
            raise CompileError(f"Line {token['line']}, column {token['column']}: expected {expected}, found {token['token']!r}")
        return self.take()

    def parse(self):
        functions, body = {}, []
        while self.peek()["type"] != "EOF":
            if self.peek()["token"] in TYPES and self.tokens[self.pos + 1]["type"] == "IDENTIFIER" and self.tokens[self.pos + 2]["token"] == "(":
                fn = self.function()
                if fn["name"] in functions:
                    raise CompileError(f"Semantic error: function '{fn['name']}' is already defined")
                functions[fn["name"]] = fn
            else:
                body.append(self.statement())
        return {"type": "Program", "body": body, "functions": functions}

    def function(self):
        return_type = self.take()["token"]
        name = self.expect(kind="IDENTIFIER")["token"]
        self.expect("(")
        params = []
        if self.peek()["token"] != ")":
            while True:
                dtype = self.expect(kind="KEYWORD")["token"]
                if dtype not in TYPES:
                    raise CompileError(f"Invalid parameter type: {dtype}")
                pname = self.expect(kind="IDENTIFIER")["token"]
                if any(p["name"] == pname for p in params):
                    raise CompileError(f"Semantic error: duplicate parameter '{pname}'")
                params.append({"datatype": dtype, "name": pname})
                if self.peek()["token"] != ",":
                    break
                self.take()
        self.expect(")")
        return {"type": "Function", "return_type": return_type, "name": name,
                "params": params, "body": self.block()}

    def statement(self):
        token = self.peek()
        if token["token"] in TYPES:
            dtype = self.take()["token"]
            name = self.expect(kind="IDENTIFIER")["token"]
            self.expect("=")
            value = self.expression()
            self.expect(";")
            return {"type": "Declaration", "datatype": dtype, "name": name, "value": value}
        if token["token"] == "print":
            self.take()
            self.expect("(")
            value = self.expression()
            self.expect(")")
            self.expect(";")
            return {"type": "Print", "value": value}
        if token["token"] == "return":
            self.take()
            if self.peek()["token"] == ";":
                raise CompileError(f"Line {self.peek()['line']}, column {self.peek()['column']}: return requires a value")
            value = self.expression()
            self.expect(";")
            return {"type": "Return", "value": value}
        if token["token"] == "if":
            self.take()
            self.expect("(")
            condition = self.expression()
            self.expect(")")
            consequent = self.block()
            alternate = self.block() if self.peek()["token"] == "else" and self.take() else []
            return {"type": "If", "condition": condition, "then": consequent, "else": alternate}
        if token["token"] == "while":
            self.take()
            self.expect("(")
            condition = self.expression()
            self.expect(")")
            return {"type": "While", "condition": condition, "body": self.block()}
        if token["token"] == "{":
            return {"type": "Block", "body": self.block()}
        if token["type"] == "IDENTIFIER":
            name = self.take()["token"]
            self.expect("=")
            value = self.expression()
            self.expect(";")
            return {"type": "Assignment", "name": name, "value": value}
        raise CompileError(f"Line {token['line']}, column {token['column']}: expected a statement")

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
            op = self.peek()["token"]
            prec = self.PRECEDENCE[op]
            if prec < min_prec:
                break
            self.take()
            left = {"type": "Binary", "op": op, "left": left, "right": self.expression(prec + 1)}
        return left

    def primary(self):
        token = self.peek()
        if token["token"] in {"-", "+"}:
            op = self.take()["token"]
            return {"type": "Unary", "op": op, "value": self.primary()}
        if token["token"] == "(":
            self.take()
            node = self.expression()
            self.expect(")")
            return node
        if token["token"] in {"true", "false"}:
            self.take()
            return {"type": "Literal", "value": token["token"] == "true", "raw": token["token"]}
        if token["type"] in {"INTEGER", "FLOAT", "STRING", "CHAR"}:
            self.take()
            value = token["token"]
            if token["type"] == "INTEGER":
                value = int(value)
            elif token["type"] == "FLOAT":
                value = float(value)
            return {"type": "Literal", "value": value, "raw": token["token"]}
        if token["type"] == "IDENTIFIER":
            name = self.take()["token"]
            if self.peek()["token"] == "(":
                self.take()
                args = []
                if self.peek()["token"] != ")":
                    while True:
                        args.append(self.expression())
                        if self.peek()["token"] != ",":
                            break
                        self.take()
                self.expect(")")
                return {"type": "Call", "name": name, "args": args}
            return {"type": "Identifier", "name": name}
        raise CompileError(f"Line {token['line']}, column {token['column']}: expected expression, found {token['token']!r}")


def _lookup(scopes, name):
    for scope in reversed(scopes):
        if name in scope:
            return scope[name]
    raise CompileError(f"Semantic error: '{name}' is not declared")


def _lookup_type(scopes, name):
    for scope in reversed(scopes):
        if name in scope:
            return scope[name]["datatype"]
    raise CompileError(f"Semantic error: '{name}' is not declared")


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


def _evaluate(node, scopes, functions, call_depth=0, symbols=None, runtime_events=None, output=None):
    kind = node["type"]
    if kind == "Literal":
        return node["value"]
    if kind == "Identifier":
        return _lookup(scopes, node["name"])["value"]
    if kind == "Unary":
        value = _evaluate(node["value"], scopes, functions, call_depth, symbols, runtime_events, output)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise CompileError("Runtime error: unary signs require a numeric value")
        return value if node["op"] == "+" else -value
    if kind == "Call":
        name = node["name"]
        if name not in functions:
            raise CompileError(f"Semantic error: function '{name}' is not defined")
        fn = functions[name]
        if len(node["args"]) != len(fn["params"]):
            raise CompileError(f"Runtime error: function '{name}' expects {len(fn['params'])} argument(s)")
        if call_depth >= 64:
            raise CompileError("Runtime error: maximum function call depth exceeded")
        values = [_evaluate(arg, scopes, functions, call_depth, symbols, runtime_events, output) for arg in node["args"]]
        local = {}
        for param, value in zip(fn["params"], values):
            _validate_type(param["datatype"], value, param["name"])
            local[param["name"]] = {"datatype": param["datatype"], "value": value}
            if symbols is not None:
                symbols.append({"identifier": param["name"], "datatype": param["datatype"], "value": value,
                                "scope": "function:" + name, "depth": 1})
            if runtime_events is not None:
                runtime_events.append({"event": "parameter", "name": param["name"], "value": value, "function": name})
        try:
            _execute(fn["body"], [scopes[0], local], functions, output if output is not None else [], symbols if symbols is not None else [], runtime_events if runtime_events is not None else [], call_depth + 1, in_function=True)
        except ReturnSignal as signal:
            _validate_type(fn["return_type"], signal.value, name)
            return signal.value
        raise CompileError(f"Runtime error: function '{name}' finished without returning a value")
    if kind == "Binary":
        op = node["op"]
        a = _evaluate(node["left"], scopes, functions, call_depth, symbols, runtime_events, output)
        if op == "&&" and not bool(a):
            return False
        if op == "||" and bool(a):
            return True
        b = _evaluate(node["right"], scopes, functions, call_depth, symbols, runtime_events, output)
        if op in {"+", "-", "*", "/", "%"} and (
            isinstance(a, bool) or isinstance(b, bool) or
            not isinstance(a, (int, float)) or not isinstance(b, (int, float))
        ):
            raise CompileError(f"Runtime error: operator {op} requires numeric operands")
        if op in {"/", "%"} and b == 0:
            raise CompileError("Runtime error: division by zero")
        ops = {
            "+": lambda: a + b, "-": lambda: a - b, "*": lambda: a * b,
            "/": lambda: a / b, "%": lambda: a % b, "==": lambda: a == b,
            "!=": lambda: a != b, "<": lambda: a < b, "<=": lambda: a <= b,
            ">": lambda: a > b, ">=": lambda: a >= b,
            "&&": lambda: bool(a) and bool(b), "||": lambda: bool(a) or bool(b),
        }
        try:
            return ops[op]()
        except (TypeError, ValueError) as exc:
            raise CompileError(f"Runtime error: incompatible operands for {op}") from exc
    raise CompileError(f"Unsupported expression node: {kind}")


def _execute(statements, scopes, functions, output, symbols, runtime_events, call_depth=0, in_function=False, loop_depth=0):
    for stmt in statements:
        kind = stmt["type"]
        if kind == "Block":
            _execute(stmt["body"], scopes + [{}], functions, output, symbols, runtime_events, call_depth, in_function, loop_depth)
        elif kind == "Declaration":
            scope = scopes[-1]
            name = stmt["name"]
            if name in scope:
                raise CompileError(f"Semantic error: '{name}' is already declared in this scope")
            value = _evaluate(stmt["value"], scopes, functions, call_depth, symbols, runtime_events, output)
            _validate_type(stmt["datatype"], value, name)
            scope[name] = {"datatype": stmt["datatype"], "value": value}
            symbols.append({"identifier": name, "datatype": stmt["datatype"], "value": value,
                            "scope": f"scope-{len(scopes)-1}", "depth": len(scopes)-1})
            runtime_events.append({"event": "declare", "name": name, "value": value, "depth": len(scopes)-1})
        elif kind == "Assignment":
            name = stmt["name"]
            target = next((s for s in reversed(scopes) if name in s), None)
            if target is None:
                raise CompileError(f"Semantic error: '{name}' is not declared")
            value = _evaluate(stmt["value"], scopes, functions, call_depth, symbols, runtime_events, output)
            _validate_type(target[name]["datatype"], value, name)
            target[name]["value"] = value
            depth = next(i for i, scope in enumerate(scopes) if scope is target)
            for record in reversed(symbols):
                if record["identifier"] == name and record["depth"] == depth:
                    record["value"] = value
                    break
            runtime_events.append({"event": "assign", "name": name, "value": value})
        elif kind == "Print":
            value = _evaluate(stmt["value"], scopes, functions, call_depth, symbols, runtime_events, output)
            output.append(str(int(value) if isinstance(value, float) and value.is_integer() else value))
        elif kind == "If":
            condition = _evaluate(stmt["condition"], scopes, functions, call_depth, symbols, runtime_events, output)
            if not isinstance(condition, bool):
                raise CompileError("Runtime error: if condition must be bool")
            _execute(stmt["then"] if condition else stmt["else"], scopes + [{}], functions, output, symbols, runtime_events, call_depth, in_function, loop_depth)
        elif kind == "While":
            if loop_depth >= 32:
                raise CompileError("Runtime error: maximum nested loop depth exceeded")
            iterations = 0
            while True:
                condition = _evaluate(stmt["condition"], scopes, functions, call_depth, symbols, runtime_events, output)
                if not isinstance(condition, bool):
                    raise CompileError("Runtime error: while condition must be bool")
                if not condition:
                    break
                iterations += 1
                if iterations > 1000:
                    raise CompileError("Runtime error: loop exceeded 1000 iterations")
                _execute(stmt["body"], scopes + [{}], functions, output, symbols, runtime_events, call_depth, in_function, loop_depth + 1)
        elif kind == "Return":
            if not in_function:
                raise CompileError("Semantic error: return is only valid inside a function")
            if stmt["value"] is None:
                raise CompileError("Semantic error: return requires a value")
            raise ReturnSignal(_evaluate(stmt["value"], scopes, functions, call_depth, symbols, runtime_events, output))


def _expr_text(node):
    kind = node["type"]
    if kind == "Literal":
        return repr(node["value"])
    if kind == "Identifier":
        return node["name"]
    if kind == "Call":
        return f"{node['name']}({', '.join(_expr_text(a) for a in node['args'])})"
    if kind == "Unary":
        return node["op"] + _expr_text(node["value"])
    return f"({_expr_text(node['left'])} {node['op']} {_expr_text(node['right'])})"


class IRBuilder:
    """Lower the AST into a readable three-address, label-and-branch IR."""
    def __init__(self):
        self.instructions = []
        self.temp = 0
        self.label = 0
        self.blocks = []

    def new_temp(self):
        self.temp += 1
        return f"t{self.temp}"

    def new_label(self, prefix="L"):
        self.label += 1
        return f"{prefix}{self.label}"

    def emit(self, text, op, **meta):
        self.instructions.append({"index": len(self.instructions), "op": op, "text": text, **meta})

    def expr(self, node):
        kind = node["type"]
        if kind in {"Literal", "Identifier"}:
            return _expr_text(node)
        if kind == "Call":
            args = [self.expr(a) for a in node["args"]]
            for arg in args:
                self.emit(f"PARAM {arg}", "param")
            target = self.new_temp()
            self.emit(f"{target} = CALL {node['name']}, {len(args)}", "call", target=target, function=node["name"])
            return target
        if kind == "Unary":
            value = self.expr(node["value"])
            target = self.new_temp()
            self.emit(f"{target} = {node['op']}{value}", "unary", target=target)
            return target
        if node["op"] in {"&&", "||"}:
            target = self.new_temp()
            decisive = self.new_label("BOOL")
            end = self.new_label("BOOL_END")
            left = self.expr(node["left"])
            jump_op = "IF_FALSE" if node["op"] == "&&" else "IF_TRUE"
            self.emit(f"{jump_op} {left} GOTO {decisive}", "branch_bool", target=decisive)
            right = self.expr(node["right"])
            self.emit(f"{jump_op} {right} GOTO {decisive}", "branch_bool", target=decisive)
            normal = "true" if node["op"] == "&&" else "false"
            special = "false" if node["op"] == "&&" else "true"
            self.emit(f"{target} = {normal}", "const", target=target)
            self.emit(f"GOTO {end}", "jump", target=end)
            self.emit(f"LABEL {decisive}", "label", label=decisive)
            self.emit(f"{target} = {special}", "const", target=target)
            self.emit(f"LABEL {end}", "label", label=end)
            return target
        left, right = self.expr(node["left"]), self.expr(node["right"])
        target = self.new_temp()
        self.emit(f"{target} = {left} {node['op']} {right}", "binary", target=target)
        return target

    def statements(self, statements):
        for stmt in statements:
            kind = stmt["type"]
            if kind == "Block":
                self.statements(stmt["body"])
            elif kind == "Declaration":
                value = self.expr(stmt["value"])
                self.emit(f"{stmt['name']} = {value}", "store", target=stmt["name"])
            elif kind == "Assignment":
                value = self.expr(stmt["value"])
                self.emit(f"{stmt['name']} = {value}", "store", target=stmt["name"])
            elif kind == "Print":
                self.emit(f"PRINT {self.expr(stmt['value'])}", "print")
            elif kind == "Return":
                self.emit(f"RETURN {self.expr(stmt['value'])}", "return")
            elif kind == "If":
                otherwise, end = self.new_label(), self.new_label()
                cond = self.expr(stmt["condition"])
                self.emit(f"IF_FALSE {cond} GOTO {otherwise}", "branch_false", target=otherwise)
                self.statements(stmt["then"])
                self.emit(f"GOTO {end}", "jump", target=end)
                self.emit(f"LABEL {otherwise}", "label", label=otherwise)
                self.statements(stmt["else"])
                self.emit(f"LABEL {end}", "label", label=end)
            elif kind == "While":
                start, end = self.new_label("LOOP"), self.new_label("EXIT")
                self.emit(f"LABEL {start}", "label", label=start)
                cond = self.expr(stmt["condition"])
                self.emit(f"IF_FALSE {cond} GOTO {end}", "branch_false", target=end)
                self.statements(stmt["body"])
                self.emit(f"GOTO {start}", "jump", target=start)
                self.emit(f"LABEL {end}", "label", label=end)

    def build(self, program):
        for name, fn in program["functions"].items():
            self.emit(f"FUNCTION {name}", "function", function=name)
            for param in fn["params"]:
                self.emit(f"PARAM_BIND {param['name']} : {param['datatype']}", "param_bind", function=name)
            self.statements(fn["body"])
            self.emit(f"END_FUNCTION {name}", "end_function", function=name)
        self.statements(program["body"])
        # Basic blocks are delimited by labels and terminators.
        current = []
        for ins in self.instructions:
            if ins["op"] == "label" and current:
                self.blocks.append(current)
                current = []
            current.append(ins)
            if ins["op"] in {"branch_false", "branch_bool", "jump", "return"}:
                self.blocks.append(current)
                current = []
        if current:
            self.blocks.append(current)
        return self.instructions, self.blocks


def _optimize(instructions):
    """Constant-fold literal TAC expressions and remove overwritten pure temporaries."""
    optimized = []
    constants = {}
    for ins in instructions:
        text = ins["text"]
        if ins["op"] == "binary":
            match = re.fullmatch(r"(t\d+) = (-?\d+(?:\.\d+)?) ([+*/%-]) (-?\d+(?:\.\d+)?)", text)
            if match:
                target, a, op, b = match.groups()
                x, y = float(a), float(b)
                if not (op in {"/", "%"} and y == 0):
                    value = {"+": lambda: x + y, "-": lambda: x - y, "*": lambda: x * y,
                             "/": lambda: x / y, "%": lambda: x % y}[op]()
                    if math.isfinite(value):
                        folded = int(value) if value.is_integer() else value
                        optimized.append({"index": len(optimized), "op": "const", "text": f"{target} = {folded}", "target": target})
                        constants[target] = folded
                        continue
        # Substitute known constants into simple uses, without crossing control-flow boundaries.
        if ins["op"] in {"label", "jump", "branch_false", "branch_bool", "function", "end_function"}:
            constants.clear()
        for name, value in constants.items():
            text = re.sub(rf"\b{re.escape(name)}\b", str(value), text)
        optimized.append({**ins, "index": len(optimized), "text": text})
        if ins.get("target") and ins["op"] not in {"const"}:
            constants.pop(ins["target"], None)
    return optimized


def compile_source(source):
    if not isinstance(source, str):
        raise CompileError("Source code must be text")
    tokens = Lexer().scan(source)
    program = Parser(tokens).parse()
    output, symbols, events = [], [], []
    global_scope = {}
    _execute(program["body"], [global_scope], program["functions"], output, symbols, events)
    builder = IRBuilder()
    tac, basic_blocks = builder.build(program)
    optimized = _optimize(tac)
    env = {name: entry["value"] for name, entry in global_scope.items()}
    bytecode = []
    for name, value in env.items():
        bytecode.extend([f"PUSH {value!r}", f"STORE {name}"])
    for value in output:
        bytecode.extend([f"PUSH {value!r}", "PRINT"])
    return {
        "success": True,
        "tokens": tokens[:-1],
        "ast": program,
        "symbols": symbols,
        "environment": env,
        "output": output,
        "runtime_events": events,
        "tac": [item["text"] for item in tac],
        "ir": tac,
        "basic_blocks": [[item["text"] for item in block] for block in basic_blocks],
        "optimized_tac": [item["text"] for item in optimized],
        "optimized_ir": optimized,
        "bytecode": bytecode,
        "metrics": {
            "tokens": len(tokens) - 1,
            "statements": len(program["body"]),
            "functions": len(program["functions"]),
            "symbols": len(symbols),
            "tac_instructions": len(tac),
            "optimized_instructions": len(optimized),
            "basic_blocks": len(basic_blocks),
        },
    }
