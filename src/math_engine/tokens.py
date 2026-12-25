from enum import Enum, auto
from dataclasses import dataclass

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

@dataclass
class Token:
	"""
	Attributes:
		token_type (TokenType): Category of the token
		val (str | int | float): The value of the token
	
	Example:
		>>> token = Token(TokenType.NUMBER, 4)
	"""
	token_type: TokenType
	val: str | int | float

	def __repr__(self):
		return f"Token({self.token_type.name}, {self.val})"