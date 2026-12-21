from enum import Enum, auto

class TokenType(Enum):
	VARIABLE = auto() # e.g. a
	ASSIGN = auto() # =
	NUMBER = auto() # e.g. 4 or 3.14
	PLUS = auto() # +
	MINUS = auto() # -
	STAR = auto() # *
	SLASH = auto() # /
	CARET = auto() # ^
	BAR = auto() # |
	DOUBLEBAR = auto() # ||
	BANG = auto() # !
	FUNC = auto() # e.g. cos or sqrt
	OPENPAREN = auto() # (
	CLOSEPAREN = auto() # )
	OPENBRACKET = auto() # [
	CLOSEBRACKET = auto() # ]
	COMMA = auto() # ,
	EOF = auto()
