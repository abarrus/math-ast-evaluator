from .tokens import Token, TokenType, EOFToken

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