from .tokenizer import tokenize
from .parser import Parser

# run this:
# PYTHONPATH=src python3 -m math_engine.fun_test

def main():
    expr = ""
    print("q to quit")
    while expr != "q":
        expr = input("Expr >>> ")
        tokens = tokenize(expr)
        print(tokens)
        parser = Parser(tokens)
        parsed = parser.parse_primary()
        print(parsed)

main()