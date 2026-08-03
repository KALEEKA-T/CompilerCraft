class Parser:

    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0

    # -------------------------
    # Current Token
    # -------------------------
    def current_token(self):
        if self.current < len(self.tokens):
            return self.tokens[self.current]
        return None

    # -------------------------
    # Move Forward
    # -------------------------
    def advance(self):
        self.current += 1

    # -------------------------
    # Main Parse Function
    # -------------------------
    def parse(self):

        ast = []

        try:

            while self.current < len(self.tokens):
                ast.append(self.declaration())

            return {
                "success": True,
                "message": "Syntax is valid.",
                "ast": ast
            }

        except Exception as e:

            return {
                "success": False,
                "message": str(e),
                "ast": []
            }

    # -------------------------
    # Declaration
    # -------------------------
    def declaration(self):

        datatype = self.expect("KEYWORD")

        identifier = self.expect("IDENTIFIER")

        self.expect("ASSIGNMENT_OPERATOR")

        value = self.value()

        delimiter = self.expect("DELIMITER")

        if delimiter["token"] != ";":
            raise Exception(
                f"Line {delimiter['line']} : Expected ';'"
            )

        return {
            "node": "Declaration",
            "datatype": datatype["token"],
            "identifier": identifier["token"],
            "value": value["token"]
        }

    # -------------------------
    # Value
    # -------------------------
    def value(self):

        token = self.current_token()

        allowed = [
            "INTEGER",
            "FLOAT",
            "CHAR",
            "STRING",
            "IDENTIFIER"
        ]

        if token is None:
            raise Exception("Unexpected end of input.")

        if token["type"] not in allowed:
            raise Exception(
                f"Line {token['line']} : Expected value but found '{token['token']}'"
            )

        self.advance()

        return token

    # -------------------------
    # Expect Token
    # -------------------------
    def expect(self, token_type):

        token = self.current_token()

        if token is None:
            raise Exception(
                f"Expected {token_type} but reached end of input."
            )

        if token["type"] != token_type:

            raise Exception(
                f"Line {token['line']} : Expected {token_type} but found '{token['token']}' ({token['type']})"
            )

        self.advance()

        return token
    