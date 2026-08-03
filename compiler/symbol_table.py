class SymbolTable:

    def __init__(self, ast):
        self.ast = ast
        self.symbols = []

    def generate(self):

        self.symbols.clear()

        for node in self.ast:

            if node["node"] == "Declaration":

                symbol = {
                    "identifier": node["identifier"],
                    "datatype": node["datatype"],
                    "value": node["value"],
                    "scope": "Global"
                }

                self.symbols.append(symbol)

        return self.symbols