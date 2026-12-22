import re
from .tokens import TokenType # dot makes it a relative import - path still works in test

def parse_number(value):
	try:
		return int(value)
	except ValueError:
		return float(value)

# The order matters.
# For instance, we must check for FUNCTION before VARIABLE,
# otherwise the c in cos will get counted as its own variable
token_matches = [
	{
		"token_type": TokenType.FUNC,
		"pattern": r"(arc|a)?(cos|sin|tan|csc|sec|cot)",
		"value_extractor": lambda f: "a"+f[3:] if f[:3] == "arc" else f
	},
	{
		"token_type": TokenType.FUNC,
		"pattern": r"sqrt|cbrt|nthroot"
	},
	{
		"token_type": TokenType.DOUBLEBAR,
		"pattern": r"\|\|"
	},
	{
		"token_type": TokenType.BAR,
		"pattern": r"\|"
	},
	{
		"token_type": TokenType.VARIABLE,
		"pattern": r"[a-zA-Z]"
	},
	{
		"token_type": TokenType.ASSIGN,
		"pattern": r"="
	},
	{
		"token_type": TokenType.NUMBER,
		"pattern": r"\d+(\.\d+)?",
		"value_extractor": parse_number
	},
	{
		"token_type": TokenType.PLUS,
		"pattern": r"\+"
	},
	{
		"token_type": TokenType.MINUS,
		"pattern": r"-"
	},
	{
		"token_type": TokenType.STAR,
		"pattern": r"\*"
	},
	{
		"token_type": TokenType.SLASH,
		"pattern": r"/"
	},
	{
		"token_type": TokenType.CARET,
		"pattern": r"\^"
	},
	{
		"token_type": TokenType.BANG,
		"pattern": r"!"
	},
	{
		"token_type": TokenType.OPENPAREN,
		"pattern": r"\("
	},
	{
		"token_type": TokenType.CLOSEPAREN,
		"pattern": r"\)"
	},
	{
		"token_type": TokenType.OPENBRACKET,
		"pattern": r"\["
	},
	{
		"token_type": TokenType.CLOSEBRACKET,
		"pattern": r"\]"
	},
	{
		"token_type": TokenType.COMMA,
		"pattern": r","
	}
]

class Token:
	"""
	Attributes:
		token_type (TokenType): Category of the token
		val (str | int | float): The value of the oken
	
	Example:
		>>> token = Token(TokenType.NUMBER, 4)
	"""
	def __init__(self, token_type, val):
		self.token_type = token_type
		self.val = val

	# TODO delete, for debugging
	def __repr__(self):
		return f"Token({self.token_type.name}, {self.val})"

def tokenize(expr):
	pos = 0
	tokens = []

	# remove all whitespace
	expr = "".join(expr.split())
	
	while pos < len(expr):
		valid_token_found = False

		for token_match in token_matches:
			pattern = re.compile(token_match["pattern"])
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
	tokens.append(Token(TokenType.EOF, None))
	return tokens

def main():
	expr = ""
	print("q to quit")
	while expr != "q":
		expr = input("Expr >>> ")
		print(tokenize(expr))

#main()
