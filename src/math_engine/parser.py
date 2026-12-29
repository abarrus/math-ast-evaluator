from .tokens import Token, TokenType, EOFToken
from .ast_nodes import (
    ASTNode,
    Assign,
    Bars,
    BinOp,
    BinOperator,
    Constant,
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
from .specs import FunctionSpec

TERM_SPECS = {
    TokenType.STAR: lambda node1, node2: BinOp(node1, BinOperator.MULTIPLY, node2),
    TokenType.SLASH: lambda node1, node2: Fraction(node1, node2),
    TokenType.MOD: lambda node1, node2: BinOp(node1, BinOperator.MOD, node2)
}

IMP_MUL_STARTS = [ TokenType.VARIABLE, TokenType.NUMBER, TokenType.OPENPAREN, TokenType.OPENBRACKET, TokenType.CONSTANT, TokenType.FUNC ]

class Parser:
    def __init__(self, tokens, specs_dict):
        if not isinstance(tokens, list):
            raise TypeError("tokens must be a list.")
        for token in tokens:
            if not isinstance(token, Token):
                raise TypeError("all items in tokens must be an instance of Token")
        if not isinstance(specs_dict, dict):
            raise TypeError("specs_dict must be a dictionary.")
        for spec in specs_dict.values():
            if not isinstance(spec, FunctionSpec):
                raise TypeError("all items in specs_dict must be instances of FunctionSpec")
        self.tokens = tokens
        self.pos = 0
        self.specs_dict = specs_dict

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

    # Level 8
    def parse(self):
        if self.current().token_type == TokenType.EOF:
            return None

        if self.peek().token_type == TokenType.ASSIGN:
            try:
                # and if this parsing returns anything other than a Variable ASTNode
                # it will throw when we create Assign()
                var = self.parse_primary()
            except ValueError:
                raise ValueError("Only a variable is allowed on the left side of an equals sign.")
            self.consume(TokenType.ASSIGN)
            expr = self.parse_expression()
            # throw if there is anything weird going on AFTER what we've parsed
            # for example x=y=5
            # it would only parse x=y
            # so this sees that at the end there is more invalid items
            self.consume(TokenType.EOF)
            return Assign(var, expr)
        else:
            expr = self.parse_expression()
            # throw if there is anything weird going on AFTER what we've parsed
            self.consume(TokenType.EOF)
            return expr

    # Level 7
    def parse_expression(self):
        node = self.parse_term()

        # subtracting is just adding -1 times the second operand
        while (token_type := self.current().token_type) in (TokenType.PLUS, TokenType.MINUS):
            self.consume(token_type)
            node2 = self.parse_term()
            if token_type == TokenType.MINUS:
                node2 = UnaryOp(node2, UnaryOperator.NEGATION)
            node = BinOp(node, BinOperator.ADD, node2)
        
        return node

    # Level 6
    def parse_term(self):
        node = self.parse_imp_mult()

        while (token_type := self.current().token_type) in TERM_SPECS:
            self.consume(token_type)
            node2 = self.parse_imp_mult()
            node = TERM_SPECS[token_type](node, node2)
        
        return node
    
    # Level 5: Implicit multiplication
    def parse_imp_mult(self):
        node = self.parse_power()

        while self.current().token_type in IMP_MUL_STARTS:
            node2 = self.parse_power()
            node = BinOp(node, BinOperator.MULTIPLY, node2)

        return node

    # Level 4
    def parse_power(self):
        node = self.parse_unary()

        while self.is_at_token(TokenType.CARET):
            self.consume(TokenType.CARET)
            if self.current() == Token(TokenType.VARIABLE, "T"):
                self.consume(TokenType.VARIABLE)
                node = UnaryOp(node, UnaryOperator.TRANSPOSE)
            else:
                # calling one level below, uncertain if this is the right approach. mess around and find out
                node2 = self.parse_unary()
                node = BinOp(node, BinOperator.POWER, node2)

        return node

    # Level 3
    def parse_unary(self):
        token = self.current()
        match token.token_type:
            case TokenType.MINUS:
                self.consume(TokenType.MINUS)
                # calls itself again so you can chain as many +'s and -'s as you want
                return UnaryOp(self.parse_unary(), UnaryOperator.NEGATION)
            case TokenType.PLUS:
                # +5 just becomes 5, you know it's positive
                self.consume(TokenType.PLUS)
                return self.parse_unary()
            case _:
                return self.parse_postfix()
    
    # Level 2
    def parse_postfix(self):
        node = self.parse_primary()
        if self.is_at_token(TokenType.BANG):
            self.consume(TokenType.BANG)
            return UnaryOp(node, UnaryOperator.FACTORIAL)
        else:
            return node

    # Level 1
    def parse_primary(self):
        token = self.current()

        match token.token_type:
            case TokenType.NUMBER:
                self.consume(TokenType.NUMBER)
                return Number(token.val)
            case TokenType.VARIABLE:
                self.consume(TokenType.VARIABLE)
                return Variable(token.val)
            case TokenType.CONSTANT:
                self.consume(TokenType.CONSTANT)
                return Constant(token.val)
            case TokenType.FUNC:
                return self.parse_call()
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
            case TokenType.OPENPAREN:
                self.consume(TokenType.OPENPAREN)
                node = self.parse_expression()
                self.consume(TokenType.CLOSEPAREN)
                return node
            case _:
                raise ValueError(f"Unexpected token type at token {self.pos}: {token.token_type}")
    
    # Level 0
    def parse_args(self, open_type, close_type):
        self.consume(open_type)
        args = []
        while not self.is_at_token(close_type):
            args.append(self.parse_expression())
            if not self.is_at_token(close_type):
                self.consume(TokenType.COMMA)
        self.consume(close_type)
        return args

    # Level 0
    def parse_call(self):
        func_name = self.consume(TokenType.FUNC).val
        args = self.parse_args(TokenType.OPENPAREN, TokenType.CLOSEPAREN)
        specs: FunctionSpec = self.specs_dict[func_name]
        return specs.build(func_name, args)