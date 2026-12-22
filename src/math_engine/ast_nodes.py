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

@dataclass(frozen=True)
class FunctionSpec:
    min_args: int
    max_args: int | None = None  # None = variadic (unbounded)

    def accepts(self, count: int) -> bool:
        return count >= self.min_args and (
            self.max_args is None or count <= self.max_args
        )

# for now ALL functions take one argument
# this is what you change later when adding more functions
FUNCTION_SPECS: dict[FunctionType, FunctionSpec] = {
    fn: FunctionSpec(min_args=1, max_args=1) for fn in FunctionType
}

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
        >>> "sqrt(9)" is equivalent to BinOp(Number(9), BinOperator.POWER, Fraction(Number(1), Number(2)))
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
class Matrix(ASTNode):
    """
    Vector or matrix
    Attributes:
        elements (list[ASTNode]): The expressions for the rows of the vector. If this is a matrix, the rows will be Matrix's
    Example:
        >>> "[2,3] is equivalent to Matrix([ Number(2), Number(3) ])
    """
    elements: list[ASTNode]