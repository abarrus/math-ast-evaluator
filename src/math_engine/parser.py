from .tokens import Token, TokenType, EOFToken
from .ast_nodes import (
    ASTNode,
    Assign,
    Bars,
    BinOp,
    BinOperator,
    Fraction,
    Function,
    FunctionType,
    Norm,
    Number,
    UnaryOp,
    UnaryOperator,
    Variable,
    Matrix,
)
from .specs import FUNCTION_SPECS, ROOT_SPECS

# arity is how many arguments a function takes
def validate_arity(name, args, specs):
    if len(args) < specs.min_args:
        raise ValueError(f"Expected at least {specs.min_args} arguments for {name}, only received {len(args)}")
    if len(args) > specs.max_args:
        raise ValueError(f"Expected at most {specs.max_args} arguments for {name}, received {len(args)}")

class Parser:
    def __init__(self, tokens):
        if not isinstance(tokens, list):
            raise TypeError("tokens must be a list.")
        for token in tokens:
            if not isinstance(token, Token):
                raise TypeError("all items in tokens must be an instance of Token")
        self.tokens = tokens
        self.pos = 0

    def current(self):
        """
        Get current token
        """
        if self.pos >= len(self.tokens):
            return EOFToken()
        return self.tokens[self.pos]

    def consume(self, expected_type):
        """
        Consume current token if type matches expected. Otherwise error
        """
        token = self.current()
        if (token.token_type == expected_type):
            if token.token_type != TokenType.EOF and self.pos < len(self.tokens):
                self.pos += 1
            return token
        else:
            raise ValueError(f"Expected token {self.pos} to be {expected_type}, found {token.token_type}")

    def peek(self):
        """
        Look ahead 1 token, returns the next token
        """
        if self.pos >= len(self.tokens) - 1:
            return EOFToken()
        return self.tokens[self.pos + 1]

    def is_at_token(self, token_type):
        return self.current().token_type == token_type

    def parse_args(self, open_type, close_type):
        self.consume(open_type)
        args = []
        while not self.is_at_token(close_type):
            args.append(self.parse_expression())
            if not self.is_at_token(close_type):
                self.consume(TokenType.COMMA)
        self.consume(close_type)
        return args

    def parse_call(self, token_type, specs_dict, get_key=str.lower):
        """
        token_type (TokenType): e.g. TokenType.FUNC or TokenType.ROOT
        specs (dict[str, FunctionSpec]): A dictionary containing all the different possible values for that tokentype, e.g. sin cos, ... and their specs (min/max params)
        """
        func_type = self.consume(token_type).val
        key = get_key(func_type)
        args = self.parse_args(TokenType.OPENPAREN, TokenType.CLOSEPAREN)
        specs: FunctionSpec = specs_dict[key]
        validate_arity(func_type, args, specs)
        return (key, args)

    # TODO write this function
    def parse_expression(self):
        return self.parse_primary()

    def parse_primary(self):
        token = self.current()

        match token.token_type:
            case TokenType.NUMBER:
                self.consume(TokenType.NUMBER)
                return Number(token.val)
            case TokenType.VARIABLE:
                self.consume(TokenType.VARIABLE)
                return Variable(token.val)
            case TokenType.FUNC:
                (func_type, args) = self.parse_call(TokenType.FUNC, FUNCTION_SPECS, lambda s: FunctionType(s))
                return Function(func_type, args)
            case TokenType.ROOT:
                (root_name, args) = self.parse_call(TokenType.ROOT, ROOT_SPECS)
                match root_name:
                    case "sqrt":
                        radicand, index = args[0], Number(2)
                    case "cbrt":
                        radicand, index = args[0], Number(3)
                    case "nthroot":
                        radicand, index = args[0], args[1]
                    case _:
                        raise ValueError(f"Unsupported root: {root_name}")
                return BinOp(radicand, BinOperator.POWER, Fraction(Number(1), index))
            case TokenType.OPENBRACKET:
                elements = self.parse_args(TokenType.OPENBRACKET, TokenType.CLOSEBRACKET)
                return Matrix(elements)
            case TokenType.DOUBLEBAR:
                self.consume(TokenType.DOUBLEBAR)
                operand = self.parse_expression()
                self.consume(TokenType.DOUBLEBAR)
                return Norm(operand)
            case TokenType.BAR:
                self.consume(TokenType.BAR)
                operand = self.parse_expression()
                self.consume(TokenType.BAR)
                return Bars(operand)
            case _:
                raise ValueError(f"Unexpected token type at token {self.pos}: {token.token_type}")