import pytest
from math_engine.parser import Parser
from math_engine.tokens import Token, TokenType, EOFToken

def test_improper_init():
    with pytest.raises(TypeError):
        Parser("not a list")
    
    with pytest.raises(TypeError):
        Parser(["a list", "but not make of Tokens"])

def test_current_and_peek_without_mutating_pos():
    tokens = [Token(TokenType.NUMBER, "1"), Token(TokenType.PLUS, "+"), EOFToken()]
    parser = Parser(tokens)

    assert parser.current() == tokens[0]
    assert parser.peek() == tokens[1]
    assert parser.pos == 0


def test_consume_advances_and_returns_consumed_token():
    t1 = Token(TokenType.NUMBER, 2)
    t2 = EOFToken()
    parser = Parser([t1, t2])

    consumed = parser.consume(TokenType.NUMBER)

    assert consumed == t1
    assert parser.pos == 1
    assert parser.current() == t2


def test_consume_eof_at_end_does_not_overflow_or_return_previous_token():
    t1 = Token(TokenType.NUMBER, 5)
    eof = EOFToken()
    parser = Parser([t1, eof])

    parser.consume(TokenType.NUMBER)
    consumed_eof = parser.consume(TokenType.EOF)

    assert consumed_eof.token_type == TokenType.EOF
    assert consumed_eof is not t1
    assert parser.pos == 1


def test_consume_empty_tokens_returns_eof_token():
    parser = Parser([])

    consumed = parser.consume(TokenType.EOF)

    assert isinstance(consumed, Token)
    assert consumed.token_type == TokenType.EOF
    assert parser.pos == 0


def test_peek_past_end_returns_eof_token():
    parser = Parser([Token(TokenType.NUMBER, "9")])

    next_tok = parser.peek()

    assert isinstance(next_tok, Token)
    assert next_tok.token_type == TokenType.EOF


@pytest.mark.parametrize(
    "tokens,expected",
    [
        ([Token(TokenType.NUMBER, "1"), EOFToken()], TokenType.PLUS),
        ([], TokenType.NUMBER),
    ],
)
def test_consume_mismatch_raises(tokens, expected):
    parser = Parser(tokens)

    with pytest.raises(ValueError):
        parser.consume(expected)