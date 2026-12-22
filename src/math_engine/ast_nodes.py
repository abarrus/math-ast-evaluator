from enum import Enum, auto, StrEnum
from dataclasses import dataclass
from typing import get_type_hints, get_origin, get_args

class ASTNode:
    def __post_init__(self):
        for field_name, expected_type in get_type_hints(type(self)).items():
            value = getattr(self, field_name)
            self._validate_type(field_name, value, expected_type)

    def _validate_type(self, name, value, expected_type):
        origin = get_origin(expected_type)

        if origin is list:
            if not isinstance(value, list):
                raise TypeError(f"{name} must be a list, got {type(value).__name__}")
            
            (item_type,) = get_args(expected_type)
            for i, item in enumerate(value):
                self._validate_type(f"{name}[{i}]", item, item_type)
        else:
            if not isinstance(value, expected_type):
                raise TypeError(f"{name} must be {expected_type}, got {type(value).__name__}")

@dataclass
class Root(ASTNode):
    """
    Attributes:
        index (ASTNode): The degree of the root (e.g. 2 for a square root)
        radicand (ASTNode): The expression whose root is being found
    
    Example:
        >>> "cbrt(6)" is equivalent to Root(Number(3), Number(6))
    """
    index: ASTNode
    radicand: ASTNode

class FunctionType(StrEnum):
    SIN = 'sin'
    COS = 'cos'
    TAN = 'tan'
    CSC = 'csc'
    SEC = 'sec'
    COT = 'cot'
    ASIN = 'asin'
    ACOS = 'acos'
    ATAN = 'atan'
    ACSC = 'acsc'
    ASEC = 'asec'
    ACOT = 'acot'

@dataclass
class Function(ASTNode):
    """
    Example:
        >>> "sin(0)" is equivalent to Function(FunctionType('sin'), Number(0))
    """
    function_type: FunctionType
    args: list[ASTNode]


@dataclass
class Norm(ASTNode):
    """
    Attributes:
        operand (ASTNode): The expression for the vector or matrix whose norm is being found
    Example:
        >>> "||x|| is equivalent to Norm(Variable('x'))
    """
    operand: ASTNode

@dataclass
class Bars(ASTNode):
    """
    Attributes:
        operand (ASTNode): The expression for the matrix whose determinant is being found,
            OR the expression whose absolute value is being found
    Example:
        >>> "|x| is equivalent to Bars(Variable('x'))
    """
    operand: ASTNode

# We don't store the value of the variable here, the Evaluator handles that
@dataclass
class Variable(ASTNode):
    """
    Example:
        >>> "a" is equivalent to Variable('a').
    """
    name: str

@dataclass
class Assign(ASTNode):
    """
    Example:
        >>> "x=5" is equivalent to Assign(Variable('x'), Number(5)).
    """
    target: Variable
    value: ASTNode

@dataclass
class Number(ASTNode):
    """
    Example:
        >>> "5" is equivalent to Number(5).
    """
    value: int | float

class BinOperator(StrEnum):
    ADD = '+'
    SUBTRACT = '-'
    MULTIPLY = '*'
    POWER = '^'

@dataclass
class BinOp(ASTNode):
    """
    Example:
        >>> "5 + 2" is equivalent to BinOp(Number(5), BinOperator.ADD, Number(2)).
    """
    left: ASTNode
    operator: BinOperator
    right: ASTNode

@dataclass
class Fraction(ASTNode):
    """
    Example:
        >>> "5/2" is equivalent to Fraction(Number(5), Number(2)).
    """
    numerator: ASTNode
    denominator: ASTNode

class UnaryOperator(Enum):
    NEGATION = auto()
    FACTORIAL = auto()
    TRANSPOSE = auto()

@dataclass
class UnaryOp(ASTNode):
    """
    Example:
        >>> "-2" is equivalent to UnaryOp(Number(5), UnaryOperator.NEGATION).
    """
    operand: ASTNode
    operator: UnaryOperator

@dataclass
class Vector(ASTNode):
    """
    Attributes:
        elements (list[ASTNode]): The expressions for the rows of the vector
    Example:
        >>> "[2,3] is equivalent to Vector([ Number(2), Number(3) ])
    """
    elements: list[ASTNode]

@dataclass
class Matrix(ASTNode):
    """
    Attributes:
        elements (list[ASTNode]): The expressions for the column vectors of the matrix
    Example:
        >>> "[ [1,2], [3,4] ] is equivalent to Matrix([ Vector([Number(1),Number(2)]), Vector([Number(3),Number(4)]) ])
    """
    columns: list[ASTNode]