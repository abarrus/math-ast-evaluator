from .tokenizer import tokenize, TOKEN_MATCHES
from .parser import Parser
from .specs import SPECS
from .evaluator import Evaluator

# run this:
# PYTHONPATH=src python3 -m math_engine.interactive

def main():
    evaluator = Evaluator()
    expr = ""
    print("q to quit")
    while True:
        expr = input("Expr >>> ")
        if expr == "q":
            break
        tokens = tokenize(expr, TOKEN_MATCHES)
        print(tokens)
        parser = Parser(tokens, SPECS)
        parsed = parser.parse()
        print(parsed)
        answer = evaluator.run(parsed)
        print(answer)
main()