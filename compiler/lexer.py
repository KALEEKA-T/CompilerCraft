import re

TOKEN_PATTERNS = [

    ("KEYWORD", r"\b(int|float|char|double|if|else|for|while|return|void|break|continue)\b"),

    ("FLOAT", r"\b\d+\.\d+\b"),

    ("INTEGER", r"\b\d+\b"),

    ("STRING", r'"[^"]*"'),

    ("CHAR", r"'[^']'"),

    ("RELATIONAL_OPERATOR", r"(<=|>=|==|!=|<|>)"),

    ("ASSIGNMENT_OPERATOR", r"="),

    ("ARITHMETIC_OPERATOR", r"(\+\+|--|\+|-|\*|/|%)"),

    ("LOGICAL_OPERATOR", r"(&&|\|\||!)"),

    ("DELIMITER", r"[;:,(){}\[\]]"),

    ("IDENTIFIER", r"\b[a-zA-Z_][a-zA-Z0-9_]*\b"),

    ("WHITESPACE", r"\s+"),

    ("UNKNOWN", r".")
]


def lexical_analyzer(code):

    tokens = []

    lines = code.splitlines()

    for line_number, line in enumerate(lines, start=1):

        position = 0

        while position < len(line):

            match = None

            for token_type, pattern in TOKEN_PATTERNS:

                regex = re.compile(pattern)

                match = regex.match(line, position)

                if match:

                    lexeme = match.group()

                    if token_type != "WHITESPACE":

                        token = {

                            "line": line_number,

                            "column": position + 1,

                            "token": lexeme,

                            "type": token_type

                        }

                        if token_type == "UNKNOWN":

                            token["error"] = f"Unknown symbol '{lexeme}'"

                        else:

                            token["error"] = ""

                        tokens.append(token)

                    position = match.end()

                    break

            if not match:

                position += 1

    return tokens