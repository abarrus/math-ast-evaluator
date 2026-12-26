import pytest

from math_engine.ast_nodes import (
    Assign,
    Bars,
    BinOp,
    BinOperator,
    Fraction,
    Function,
    FunctionType,
    Matrix,
    Norm,
    Number,
    Variable,
    UnaryOp, UnaryOperator
)
from math_engine.parser import Parser
from math_engine.tokens import EOFToken, Token, TokenType
from math_engine.specs import SPECS

OPENPAREN = Token(TokenType.OPENPAREN, "(")
CLOSEPAREN = Token(TokenType.CLOSEPAREN, "(")
COMMA = Token(TokenType.COMMA, ",")

def test_improper_init():
    with pytest.raises(TypeError):
        Parser("not a list")
    
    with pytest.raises(TypeError):
        Parser(["a list", "but not make of Tokens"])

def test_current_and_peek_without_mutating_pos():
    tokens = [Token(TokenType.NUMBER, 1), Token(TokenType.PLUS, "+"), EOFToken()]
    parser = Parser(tokens, SPECS)

    assert parser.current() == tokens[0]
    assert parser.peek() == tokens[1]
    assert parser.pos == 0


def test_consume_advances_and_returns_consumed_token():
    t1 = Token(TokenType.NUMBER, 2)
    t2 = EOFToken()
    parser = Parser([t1, t2], SPECS)

    consumed = parser.consume(TokenType.NUMBER)

    assert consumed == t1
    assert parser.pos == 1
    assert parser.current() == t2


def test_consume_eof_at_end_does_not_overflow_or_return_previous_token():
    t1 = Token(TokenType.NUMBER, 5)
    eof = EOFToken()
    parser = Parser([t1, eof], SPECS)

    parser.consume(TokenType.NUMBER)
    consumed_eof = parser.consume(TokenType.EOF)

    assert consumed_eof.token_type == TokenType.EOF
    assert consumed_eof is not t1
    assert parser.pos == 1


def test_consume_empty_tokens_returns_eof_token():
    parser = Parser([], SPECS)

    consumed = parser.consume(TokenType.EOF)

    assert isinstance(consumed, Token)
    assert consumed.token_type == TokenType.EOF
    assert parser.pos == 0


def test_peek_past_end_returns_eof_token():
    parser = Parser([Token(TokenType.NUMBER, 9)], SPECS)

    next_tok = parser.peek()

    assert isinstance(next_tok, Token)
    assert next_tok.token_type == TokenType.EOF


@pytest.mark.parametrize(
    "tokens,expected",
    [
        ([Token(TokenType.NUMBER, 1), EOFToken()], TokenType.PLUS),
        ([], TokenType.NUMBER),
    ],
)
def test_consume_mismatch_raises(tokens, expected):
    parser = Parser(tokens, SPECS)

    with pytest.raises(ValueError):
        parser.consume(expected)

@pytest.mark.parametrize(
    "tokens,expected_ast",
    [
        ([Token(TokenType.NUMBER, 1), EOFToken()], Number(1)),
        ([Token(TokenType.VARIABLE, "x"), EOFToken()], Variable("x")),

        ([Token(TokenType.FUNC, "sin"), OPENPAREN, Token(TokenType.NUMBER, 1), CLOSEPAREN, EOFToken()], Function(FunctionType.SIN, [Number(1)])),
        # Both arccos and acos Tokens should turn to FunctionType.ACOS
        ([Token(TokenType.FUNC, "arccos"), OPENPAREN, Token(TokenType.VARIABLE, "m"), CLOSEPAREN, EOFToken()], Function(FunctionType.ACOS, [Variable("m")])),
        ([Token(TokenType.FUNC, "acos"), OPENPAREN, Token(TokenType.VARIABLE, "m"), CLOSEPAREN, EOFToken()], Function(FunctionType.ACOS, [Variable("m")])),

        # test sqrt, cbrt, and nthroot
        ([Token(TokenType.FUNC, "sqrt"), OPENPAREN, Token(TokenType.NUMBER, 9), CLOSEPAREN, EOFToken()], BinOp(Number(9), BinOperator.POWER, Fraction(Number(1), Number(2)))),
        ([Token(TokenType.FUNC, "cbrt"), OPENPAREN, Token(TokenType.NUMBER, 9), CLOSEPAREN, EOFToken()], BinOp(Number(9), BinOperator.POWER, Fraction(Number(1), Number(3)))),
        ([Token(TokenType.FUNC, "nthroot"), OPENPAREN, Token(TokenType.NUMBER, 9), COMMA, Token(TokenType.NUMBER, 50), CLOSEPAREN, EOFToken()], BinOp(Number(9), BinOperator.POWER, Fraction(Number(1), Number(50)))),

        # tests matrix and bars at once
        ([Token(TokenType.OPENBRACKET, "["), Token(TokenType.NUMBER, 1), COMMA, Token(TokenType.BAR, "|"), Token(TokenType.NUMBER, 3), Token(TokenType.BAR, "|"), Token(TokenType.CLOSEBRACKET, "]"), EOFToken()], Matrix([Number(1), Bars(Number(3))]))
    ],
)
def test_parse_primary(tokens, expected_ast):
    parser = Parser(tokens, SPECS)

    # I can do this
    # since my ASTNodes are all dataclasses
    # and dataclasses automatically implement __eq__
    # which checks that all fields are equal
    assert parser.parse() == expected_ast

@pytest.mark.parametrize(
    "tokens,expected_ast",
    [
        ([Token(TokenType.NUMBER, 2), Token(TokenType.BANG, "!"), EOFToken()], UnaryOp(Number(2), UnaryOperator.FACTORIAL)),
        ([Token(TokenType.NUMBER, 2), EOFToken()], Number(2))
    ]
)
def test_parse_postfix(tokens, expected_ast):
    parser = Parser(tokens, SPECS)

    assert parser.parse() == expected_ast

@pytest.mark.parametrize(
    "tokens,expected_ast",
    [
        ([Token(TokenType.MINUS, "-"), Token(TokenType.NUMBER, 2), EOFToken()], UnaryOp(Number(2), UnaryOperator.NEGATION)),
        ([Token(TokenType.PLUS, "+"), Token(TokenType.NUMBER, 2), EOFToken()], Number(2)),
    ]
)
def test_parse_unary(tokens, expected_ast):
    parser = Parser(tokens, SPECS)

    assert parser.parse() == expected_ast

@pytest.mark.parametrize(
    "tokens,expected_ast",
    [
        ([Token(TokenType.NUMBER, 2), Token(TokenType.CARET, "^"), Token(TokenType.DOUBLEBAR, "||"), Token(TokenType.VARIABLE, "k"), Token(TokenType.DOUBLEBAR, "||"), EOFToken()], BinOp(Number(2), BinOperator.POWER, Norm(Variable("k")))),
        ([Token(TokenType.NUMBER, 2), Token(TokenType.CARET, "^"), Token(TokenType.VARIABLE, "T"), EOFToken()], UnaryOp(Number(2), UnaryOperator.TRANSPOSE)),
        # test multiple carets chained: 2^3^4
        ([Token(TokenType.NUMBER, 2), Token(TokenType.CARET, "^"), Token(TokenType.NUMBER, 3), Token(TokenType.CARET, "^"), Token(TokenType.NUMBER, 4), EOFToken()], BinOp(BinOp(Number(2), BinOperator.POWER, Number(3)), BinOperator.POWER, Number(4)))
    ]
)
def test_parse_power(tokens, expected_ast):
    parser = Parser(tokens, SPECS)

    assert parser.parse() == expected_ast

@pytest.mark.parametrize(
    "tokens",
    [
        ([Token(TokenType.NUMBER, 2), Token(TokenType.CARET, "^"), EOFToken()]),
        ([Token(TokenType.NUMBER, 2), Token(TokenType.CARET, "^"), Token(TokenType.PLUS, "+"), EOFToken()]),
    ]
)
def test_parse_power_raises(tokens):
    parser = Parser(tokens, SPECS)

    with pytest.raises(ValueError):
        parser.parse()

@pytest.mark.parametrize(
    "tokens,expected_ast",
    [
        ([Token(TokenType.NUMBER, 2), Token(TokenType.STAR, "*"), Token(TokenType.NUMBER, 3), Token(TokenType.CARET, "^"), Token(TokenType.VARIABLE, "o"), EOFToken()], BinOp(Number(2), BinOperator.MULTIPLY, BinOp(Number(3), BinOperator.POWER, Variable("o")))),
        ([Token(TokenType.NUMBER, 2), Token(TokenType.SLASH, "/"), Token(TokenType.NUMBER, 3), Token(TokenType.CARET, "^"), Token(TokenType.VARIABLE, "o"), EOFToken()], Fraction(Number(2), BinOp(Number(3), BinOperator.POWER, Variable("o")))),
        ([Token(TokenType.NUMBER, 2), Token(TokenType.MOD, "%"), Token(TokenType.NUMBER, 3), Token(TokenType.CARET, "^"), Token(TokenType.VARIABLE, "o"), EOFToken()], BinOp(Number(2), BinOperator.MOD, BinOp(Number(3), BinOperator.POWER, Variable("o")))),
    ]
)
def test_parse_term(tokens, expected_ast):
    parser = Parser(tokens, SPECS)

    assert parser.parse() == expected_ast

@pytest.mark.parametrize(
    "tokens",
    [
        ([Token(TokenType.NUMBER, 2), Token(TokenType.STAR, "*"), EOFToken()]),
        ([Token(TokenType.NUMBER, 2), Token(TokenType.CARET, "%"), Token(TokenType.PLUS, "%"), EOFToken()]),
    ]
)
def test_parse_term_raises(tokens):
    parser = Parser(tokens, SPECS)

    with pytest.raises(ValueError):
        parser.parse()

@pytest.mark.parametrize(
    "tokens,expected_ast",
    [
        ([Token(TokenType.NUMBER, 5), Token(TokenType.PLUS, "+"), Token(TokenType.NUMBER, 6), Token(TokenType.STAR, "*"), Token(TokenType.NUMBER, 7), EOFToken()], BinOp(Number(5), BinOperator.ADD, BinOp(Number(6), BinOperator.MULTIPLY, Number(7)))),
        ([Token(TokenType.NUMBER, 5), Token(TokenType.PLUS, "+"), Token(TokenType.NUMBER, 6), Token(TokenType.PLUS, "+"), Token(TokenType.NUMBER, 7), EOFToken()], BinOp(BinOp(Number(5), BinOperator.ADD, Number(6)), BinOperator.ADD, Number(7)))
    ]
)
def test_parse_expression(tokens, expected_ast):
    parser = Parser(tokens, SPECS)

    assert parser.parse() == expected_ast

@pytest.mark.parametrize(
    "tokens",
    [
        ([Token(TokenType.NUMBER, 2), Token(TokenType.PLUS, "+"), EOFToken()]),
        ([Token(TokenType.NUMBER, 2), Token(TokenType.PLUS, "+"), Token(TokenType.STAR, "*"), EOFToken()]),
    ]
)
def test_parse_expression_raises(tokens):
    parser = Parser(tokens, SPECS)

    with pytest.raises(ValueError):
        parser.parse()

@pytest.mark.parametrize(
    "tokens,expected_ast",
    [
        ([Token(TokenType.VARIABLE, "a"), Token(TokenType.ASSIGN, "="), Token(TokenType.NUMBER, 8), EOFToken()], Assign(Variable("a"), Number(8))),
        ([Token(TokenType.VARIABLE, "a"), Token(TokenType.ASSIGN, "="), Token(TokenType.NUMBER, 2), Token(TokenType.STAR, "*"), Token(TokenType.NUMBER, 3), Token(TokenType.CARET, "^"), Token(TokenType.VARIABLE, "o"), EOFToken()], Assign(Variable("a"), BinOp(Number(2), BinOperator.MULTIPLY, BinOp(Number(3), BinOperator.POWER, Variable("o")))))
    ]
)
def test_parse(tokens, expected_ast):
    parser = Parser(tokens, SPECS)

    assert parser.parse() == expected_ast

@pytest.mark.parametrize(
    "tokens",
    [
        # incomplete
        ([Token(TokenType.VARIABLE, "f"), Token(TokenType.ASSIGN, "="), EOFToken()]),
        # anything other than one variable on the left side of ASSIGN
        ([Token(TokenType.NUMBER, 2), Token(TokenType.PLUS, "+"), Token(TokenType.NUMBER, 2), Token(TokenType.ASSIGN, "="), Token(TokenType.VARIABLE, "f"), EOFToken()]),
        ([Token(TokenType.VARIABLE, "x"), Token(TokenType.VARIABLE, "y"), Token(TokenType.ASSIGN, "="), Token(TokenType.VARIABLE, "f"), EOFToken()]),
        # multiple equals in an expression
        ([Token(TokenType.VARIABLE, "a"), Token(TokenType.ASSIGN, "="), Token(TokenType.VARIABLE, "m"), Token(TokenType.ASSIGN, "="), Token(TokenType.NUMBER, 8), EOFToken()])
    ]
)
def test_parse_raises(tokens):
    parser = Parser(tokens, SPECS)

    with pytest.raises(ValueError):
        parser.parse()

@pytest.mark.parametrize(
    "tokens,expected_ast",
    [
        # 6a -> 6*a
        ([Token(TokenType.NUMBER, 6), Token(TokenType.VARIABLE, "a"), EOFToken()], BinOp(Number(6), BinOperator.MULTIPLY, Variable("a"))),
        # a6 -> a*6
        ([Token(TokenType.VARIABLE, "a"), Token(TokenType.NUMBER, 6), EOFToken()], BinOp(Variable("a"), BinOperator.MULTIPLY, Number(6))),
        # a[1,2] -> a*[1,2]
        ([Token(TokenType.VARIABLE, "a"), Token(TokenType.OPENBRACKET, "["), Token(TokenType.NUMBER, 1), Token(TokenType.COMMA, ","), Token(TokenType.NUMBER, 2), Token(TokenType.CLOSEBRACKET, "]"), EOFToken()], BinOp(Variable("a"), BinOperator.MULTIPLY, Matrix([Number(1), Number(2)]))),
        # a(5+3) -> a*(5+3)
        ([Token(TokenType.VARIABLE, "a"), Token(TokenType.OPENPAREN, "("), Token(TokenType.NUMBER, 5), Token(TokenType.PLUS, "+"), Token(TokenType.NUMBER, 3), Token(TokenType.CLOSEPAREN, ")"), EOFToken()], BinOp(Variable("a"), BinOperator.MULTIPLY, BinOp(Number(5), BinOperator.ADD, Number(3)))),
        # (5+3)a -> (5+3)*a
        ([Token(TokenType.OPENPAREN, "("), Token(TokenType.NUMBER, 5), Token(TokenType.PLUS, "+"), Token(TokenType.NUMBER, 3), Token(TokenType.CLOSEPAREN, ")"), Token(TokenType.VARIABLE, "a"), EOFToken()], BinOp(BinOp(Number(5), BinOperator.ADD, Number(3)), BinOperator.MULTIPLY, Variable("a"))),
        # abc -> (a*b)*c
        ([Token(TokenType.VARIABLE, "a"), Token(TokenType.VARIABLE, "b"), Token(TokenType.VARIABLE, "c"), EOFToken()], BinOp(BinOp(Variable("a"), BinOperator.MULTIPLY, Variable("b")), BinOperator.MULTIPLY, Variable("c"))),
    ]
)
def test_implicit_multiplication(tokens, expected_ast):
    parser = Parser(tokens, SPECS)

    assert parser.parse() == expected_ast

# we can't allow implicit multiplication for bars because it's ambiguous
# could have |x+3|y|| and the parser cant tell the bar after 3 is or isnt a closing bar
@pytest.mark.parametrize(
    "tokens",
    [
        # x|3|
        ([Token(TokenType.VARIABLE, "x"), Token(TokenType.BAR, "|"), Token(TokenType.NUMBER, 3), Token(TokenType.BAR, "|"), EOFToken()]),
    ]
)
def test_forbidden_implicit_multiplication(tokens):
    parser = Parser(tokens, SPECS)

    with pytest.raises(ValueError):
        parser.parse()