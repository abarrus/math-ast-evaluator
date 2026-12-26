import re
from .tokens import Token, TokenType, EOFToken # dot makes it a relative import - path still works in test
from .specs import TRIG_FUNCS_PATTERN, ROOT_FUNCS_PATTERN, LOG_FUNCS_PATTERN

def parse_number(value):
	try:
		return int(value)
	except ValueError:
		return float(value)

# The order matters.
# For instance, we must check for FUNCTION before VARIABLE,
# otherwise the c in cos will get counted as its own variable
TOKEN_MATCHES = (
	{
		"token_type": TokenType.FUNC,
		"pattern": re.compile(rf"{TRIG_FUNCS_PATTERN}|{ROOT_FUNCS_PATTERN}|{LOG_FUNCS_PATTERN}", re.IGNORECASE),
		"value_extractor": str.lower
	},
	{
		"token_type": TokenType.CONSTANT,
		"pattern": re.compile(r"pi|e", re.IGNORECASE),
		"value_extractor": str.lower
	},
	{
		"token_type": TokenType.DOUBLEBAR,
		"pattern": re.compile(r"\|\|")
	},
	{
		"token_type": TokenType.BAR,
		"pattern": re.compile(r"\|")
	},
	{
		"token_type": TokenType.VARIABLE,
		"pattern": re.compile(r"[a-zA-Z](_[a-zA-Z0-9]+)?")
	},
	{
		"token_type": TokenType.ASSIGN,
		"pattern": re.compile(r"=")
	},
	{
		"token_type": TokenType.NUMBER,
		"pattern": re.compile(r"\d+(\.\d+)?"),
		"value_extractor": parse_number
	},
	{
		"token_type": TokenType.PLUS,
		"pattern": re.compile(r"\+")
	},
	{
		"token_type": TokenType.MINUS,
		"pattern": re.compile(r"-")
	},
	{
		"token_type": TokenType.STAR,
		"pattern": re.compile(r"\*")
	},
	{
		"token_type": TokenType.SLASH,
		"pattern": re.compile(r"/")
	},
	{
		"token_type": TokenType.CARET,
		"pattern": re.compile(r"\^")
	},
	{
		"token_type": TokenType.MOD,
		"pattern": re.compile(r"%")
	},
	{
		"token_type": TokenType.BANG,
		"pattern": re.compile(r"!")
	},
	{
		"token_type": TokenType.OPENPAREN,
		"pattern": re.compile(r"\(")
	},
	{
		"token_type": TokenType.CLOSEPAREN,
		"pattern": re.compile(r"\)")
	},
	{
		"token_type": TokenType.OPENBRACKET,
		"pattern": re.compile(r"\[")
	},
	{
		"token_type": TokenType.CLOSEBRACKET,
		"pattern": re.compile(r"\]")
	},
	{
		"token_type": TokenType.COMMA,
		"pattern": re.compile(r",")
	}
)

def tokenize(expr, token_matches):
	pos = 0
	tokens = []
	
	while pos < len(expr):
		# ignore space here instead of stripping all spaces at the beginning
		# so that pos correctly shows position in the string
		# and stuff like "c os" wont be marked as "cos"
		if expr[pos].isspace():
			pos += 1
			continue

		valid_token_found = False

		for token_match in token_matches:
			pattern = token_match["pattern"]
			match = pattern.match(expr, pos)
			
			if match:
				t_type = token_match["token_type"]
				value_extractor = token_match["value_extractor"] if "value_extractor" in token_match else lambda x: x
				val = value_extractor(match.group())
				tokens.append(Token(t_type, val))

				pos = match.end()
				valid_token_found = True
				break

		if not valid_token_found:
			raise ValueError(f"Unknown token '{expr[pos]}' at position {pos}")
	tokens.append(EOFToken())
	return tokens