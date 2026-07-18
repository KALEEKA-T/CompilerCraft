import re

KEYWORDS = {
    "int",
    "float",
    "char",
    "if",
    "else",
    "while",
    "return",
    "for",
    "void"
}

OPERATORS = {
    "+", "-", "*", "/", "=",
    "==", "<", ">", "<=", ">=", "!="
}

DELIMITERS = {
    ";", ",", "(", ")", "{", "}"
}


def lexical_analyzer(code):

    tokens = []

    pattern = r'\w+|==|!=|<=|>=|[+\-*/=;(),{}<>]'

    for token in re.findall(pattern, code):

        if token in KEYWORDS:
            token_type = "Keyword"

        elif token in OPERATORS:
            token_type = "Operator"

        elif token in DELIMITERS:
            token_type = "Delimiter"

        elif token.isdigit():
            token_type = "Number"

        else:
            token_type = "Identifier"

        tokens.append((token, token_type))

    return tokens
