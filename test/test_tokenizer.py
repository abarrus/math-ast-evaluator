import pytest

from math_engine.tokenizer import tokenize, Token, TOKEN_MATCHES
from math_engine.tokens import TokenType

@pytest.mark.parametrize(
	"expr, expected_tokens",
	[
		(
			"2+3",
			[
				(TokenType.NUMBER, 2),
				(TokenType.PLUS, "+"),
				(TokenType.NUMBER, 3),
			],
		),
		(
			"a=3.14!",
			[
				(TokenType.VARIABLE, "a"),
				(TokenType.ASSIGN, "="),
				(TokenType.NUMBER, 3.14),
				(TokenType.BANG, "!"),
			],
		),
		(
			"||xcos|",
			[
				(TokenType.DOUBLEBAR, "||"),
				(TokenType.VARIABLE, "x"),
				(TokenType.FUNC, "cos"),
				(TokenType.BAR, "|"),
			],
		),
		(
			"y = -x * 2.5 / 4^2",
			[
				(TokenType.VARIABLE, "y"),
				(TokenType.ASSIGN, "="),
				(TokenType.MINUS, "-"),
				(TokenType.VARIABLE, "x"),
				(TokenType.STAR, "*"),
				(TokenType.NUMBER, 2.5),
				(TokenType.SLASH, "/"),
				(TokenType.NUMBER, 4),
				(TokenType.CARET, "^"),
				(TokenType.NUMBER, 2),
			],
		),
		(
			"(a + b) * [1, 2.5, -3]",
			[
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "a"),
				(TokenType.PLUS, "+"),
				(TokenType.VARIABLE, "b"),
				(TokenType.CLOSEPAREN, ")"),
				(TokenType.STAR, "*"),
				(TokenType.OPENBRACKET, "["),
				(TokenType.NUMBER, 1),
				(TokenType.COMMA, ","),
				(TokenType.NUMBER, 2.5),
				(TokenType.COMMA, ","),
				(TokenType.MINUS, "-"),
				(TokenType.NUMBER, 3),
				(TokenType.CLOSEBRACKET, "]"),
			],
		),
		(
			"sin(x) + cos(x) + tan(x) + csc(x) + sec(x) + cot(x)",
			[
				(TokenType.FUNC, "sin"),
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "x"),
				(TokenType.CLOSEPAREN, ")"),
				(TokenType.PLUS, "+"),
				(TokenType.FUNC, "cos"),
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "x"),
				(TokenType.CLOSEPAREN, ")"),
				(TokenType.PLUS, "+"),
				(TokenType.FUNC, "tan"),
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "x"),
				(TokenType.CLOSEPAREN, ")"),
				(TokenType.PLUS, "+"),
				(TokenType.FUNC, "csc"),
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "x"),
				(TokenType.CLOSEPAREN, ")"),
				(TokenType.PLUS, "+"),
				(TokenType.FUNC, "sec"),
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "x"),
				(TokenType.CLOSEPAREN, ")"),
				(TokenType.PLUS, "+"),
				(TokenType.FUNC, "cot"),
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "x"),
				(TokenType.CLOSEPAREN, ")"),
			],
		),
		(
			"arcsin(u) + arccos(u) + arctan(u) + arccsc(u) + arcsec(u) + arccot(u)",
			[
				(TokenType.FUNC, "arcsin"),
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "u"),
				(TokenType.CLOSEPAREN, ")"),
				(TokenType.PLUS, "+"),
				(TokenType.FUNC, "arccos"),
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "u"),
				(TokenType.CLOSEPAREN, ")"),
				(TokenType.PLUS, "+"),
				(TokenType.FUNC, "arctan"),
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "u"),
				(TokenType.CLOSEPAREN, ")"),
				(TokenType.PLUS, "+"),
				(TokenType.FUNC, "arccsc"),
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "u"),
				(TokenType.CLOSEPAREN, ")"),
				(TokenType.PLUS, "+"),
				(TokenType.FUNC, "arcsec"),
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "u"),
				(TokenType.CLOSEPAREN, ")"),
				(TokenType.PLUS, "+"),
				(TokenType.FUNC, "arccot"),
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "u"),
				(TokenType.CLOSEPAREN, ")"),
			],
		),
		(
			"asin(u) + acos(u) + atan(u) + acsc(u) + asec(u) + acot(u)",
			[
				(TokenType.FUNC, "asin"),
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "u"),
				(TokenType.CLOSEPAREN, ")"),
				(TokenType.PLUS, "+"),
				(TokenType.FUNC, "acos"),
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "u"),
				(TokenType.CLOSEPAREN, ")"),
				(TokenType.PLUS, "+"),
				(TokenType.FUNC, "atan"),
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "u"),
				(TokenType.CLOSEPAREN, ")"),
				(TokenType.PLUS, "+"),
				(TokenType.FUNC, "acsc"),
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "u"),
				(TokenType.CLOSEPAREN, ")"),
				(TokenType.PLUS, "+"),
				(TokenType.FUNC, "asec"),
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "u"),
				(TokenType.CLOSEPAREN, ")"),
				(TokenType.PLUS, "+"),
				(TokenType.FUNC, "acot"),
				(TokenType.OPENPAREN, "("),
				(TokenType.VARIABLE, "u"),
				(TokenType.CLOSEPAREN, ")"),
			],
		),
		(
			"sqrt(9) + cbrt(8) + nthroot(16, 4)",
			[
				(TokenType.FUNC, "sqrt"),
				(TokenType.OPENPAREN, "("),
				(TokenType.NUMBER, 9),
				(TokenType.CLOSEPAREN, ")"),
				(TokenType.PLUS, "+"),
				(TokenType.FUNC, "cbrt"),
				(TokenType.OPENPAREN, "("),
				(TokenType.NUMBER, 8),
				(TokenType.CLOSEPAREN, ")"),
				(TokenType.PLUS, "+"),
				(TokenType.FUNC, "nthroot"),
				(TokenType.OPENPAREN, "("),
				(TokenType.NUMBER, 16),
				(TokenType.COMMA, ","),
				(TokenType.NUMBER, 4),
				(TokenType.CLOSEPAREN, ")"),
			],
		),
		(
			"m = [[1, 2], [3, |v|]]",
			[
				(TokenType.VARIABLE, "m"),
				(TokenType.ASSIGN, "="),
				(TokenType.OPENBRACKET, "["),
				(TokenType.OPENBRACKET, "["),
				(TokenType.NUMBER, 1),
				(TokenType.COMMA, ","),
				(TokenType.NUMBER, 2),
				(TokenType.CLOSEBRACKET, "]"),
				(TokenType.COMMA, ","),
				(TokenType.OPENBRACKET, "["),
				(TokenType.NUMBER, 3),
				(TokenType.COMMA, ","),
				(TokenType.BAR, "|"),
				(TokenType.VARIABLE, "v"),
				(TokenType.BAR, "|"),
				(TokenType.CLOSEBRACKET, "]"),
				(TokenType.CLOSEBRACKET, "]"),
			],
		),
		(
			"c osx",
			[
				(TokenType.VARIABLE, "c"),
				(TokenType.VARIABLE, "o"),
				(TokenType.VARIABLE, "s"),
				(TokenType.VARIABLE, "x")
			]
		),
		(
			"COS",
			[
				(TokenType.FUNC, "cos"),
			]
		),
		(
			"PI",
			[
				(TokenType.CONSTANT, "pi"),
			]
		),
		(
			"e",
			[
				(TokenType.CONSTANT, "e"),
			]
		)
	],
)
def test_working_expr(expr, expected_tokens):
	actual_tokens = [(t.token_type, t.val) for t in tokenize(expr, TOKEN_MATCHES)]
	assert actual_tokens == expected_tokens + [(TokenType.EOF, None)]

@pytest.mark.parametrize("expr", ["a.c", "4+$", ":"])
def test_broken_expr(expr):
	with pytest.raises(ValueError):
		tokenize(expr, TOKEN_MATCHES)

@pytest.mark.parametrize("expr", ["", "     ", "    "])
def test_empty(expr):
	tokens = tokenize(expr, TOKEN_MATCHES)
	assert len(tokens) == 1
	assert tokens[0].token_type == TokenType.EOF
	assert tokens[0].val == None
