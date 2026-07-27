class Parser:

    def __init__(self, tokens):

        self.tokens = tokens
        self.current = 0

    def current_token(self):

        if self.current < len(self.tokens):
            return self.tokens[self.current]

        return None

    def advance(self):

        self.current += 1

    def parse(self):

        try:

            self.declaration()

            if self.current != len(self.tokens):
                token = self.current_token()
                return {
                    "success": False,
                    "message": f"Unexpected token '{token['token']}'"
                }

            return {
                "success": True,
                "message": "Syntax is valid."
            }

        except Exception as e:

            return {
                "success": False,
                "message": str(e)
            }

    def declaration(self):

        self.expect("KEYWORD")

        self.expect("IDENTIFIER")

        self.expect("ASSIGNMENT_OPERATOR")

        token = self.current_token()

        if token["type"] not in ["INTEGER", "FLOAT", "CHAR", "STRING", "IDENTIFIER"]:
            raise Exception(
                f"Expected value but found '{token['token']}'"
            )

        self.advance()

        self.expect("DELIMITER")

    def expect(self, token_type):

        token = self.current_token()

        if token is None:
            raise Exception(f"Expected {token_type} but reached end of input.")

        if token["type"] != token_type:
            raise Exception(
                f"Expected {token_type} but found '{token['token']}' ({token['type']})"
            )

        self.advance()