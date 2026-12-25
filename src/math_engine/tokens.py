from enum import Enum, auto

class TokenType(Enum):
	CONSTANT = auto() # e.g. pi, e...
	VARIABLE = auto() # e.g. a
	ASSIGN = auto() # =
	NUMBER = auto() # e.g. 4 or 3.14
	PLUS = auto() # +
	MINUS = auto() # -
	STAR = auto() # *
	SLASH = auto() # /
	CARET = auto() # ^
	MOD = auto() # %
	BAR = auto() # |
	DOUBLEBAR = auto() # ||
	BANG = auto() # !
	# anything with arguments in parentheses. e.g. cos, sin, sqrt
	FUNC = auto()
	OPENPAREN = auto() # (
	CLOSEPAREN = auto() # )
	OPENBRACKET = auto() # [
	CLOSEBRACKET = auto() # ]
	COMMA = auto() # ,
	EOF = auto()

def EOFToken():
	return Token(TokenType.EOF, None)

class Token:
	"""
	Attributes:
		token_type (TokenType): Category of the token
		val (str | int | float): The value of the token
	
	Example:
		>>> token = Token(TokenType.NUMBER, 4)
	"""
	def __init__(self, token_type, val):
		self.token_type = token_type
		self.val = val

	# TODO delete, for debugging
	def __repr__(self):
		return f"Token({self.token_type.name}, {self.val})"