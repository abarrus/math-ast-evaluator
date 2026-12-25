from .tokenizer import tokenize, TOKEN_MATCHES
from .parser import Parser
from .specs import SPECS

# run this:
# PYTHONPATH=src python3 -m math_engine.interactive

def main():
    expr = ""
    print("q to quit")
    while expr != "q":
        expr = input("Expr >>> ")
        tokens = tokenize(expr, TOKEN_MATCHES)
        print(tokens)
        parser = Parser(tokens, SPECS)
        parsed = parser.parse_expression()
        print(parsed)

main()