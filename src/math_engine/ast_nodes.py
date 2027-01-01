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

    def __mul__(self, other):
        return BinOp(self, BinOperator.MULTIPLY, other)

    def __add__(self, other):
        return BinOp(self, BinOperator.ADD, other)
    
    def __truediv__(self, other):
        return Fraction(self, other)
    
    def __power__(self, other):
        return BinOp(self, BinOperator.POWER, other)

    def __sub__(self, other):
        return BinOp(self, BinOperator.ADD, UnaryOp(other, UnaryOperator.NEGATION))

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
    
    LOG = 'log'

@dataclass
class Function(ASTNode):
    """
    Example:
        >>> "sin(0)" is equivalent to Function(FunctionType('sin'), Number(0))
    """
    function_type: FunctionType
    args: list[ASTNode]

    def __repr__(self):
        return f"{self.function_type}({",".join(map(str, self.args))})"


@dataclass
class Norm(ASTNode):
    """
    Attributes:
        operand (ASTNode): The expression for the vector or matrix whose norm is being found
    Example:
        >>> "||x|| is equivalent to Norm(Variable('x'))
    """
    operand: ASTNode

    def __repr__(self):
        return f"||{self.operand}||"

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

    def __repr__(self):
        return f"|{self.operand}|"

# We don't store the value of the variable here, the Evaluator handles that
@dataclass
class Variable(ASTNode):
    """
    Example:
        >>> "a" is equivalent to Variable('a').
    """
    name: str

    def __repr__(self):
        return f"{self.name}"

@dataclass
class Constant(ASTNode):
    """
    Example:
        >>> "pi" is equivalent to Constant('pi').
    """
    name: str

    def __repr__(self):
        return f"{self.name}"

@dataclass
class Assign(ASTNode):
    """
    Example:
        >>> "x=5" is equivalent to Assign(Variable('x'), Number(5)).
    """
    target: Variable
    value: ASTNode

    def __repr__(self):
        return f"{self.target} = {self.value}"

@dataclass
class Number(ASTNode):
    """
    Example:
        >>> "5" is equivalent to Number(5).
    """
    value: int | float

    def __repr__(self):
        return f"{self.value}"

# Binary Operator
class BinOperator(StrEnum):
    ADD = '+'
    MULTIPLY = '*'
    POWER = '^'
    MOD = '%'

# Binary Operation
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

    def __repr__(self):
        if self.operator == BinOperator.POWER and isinstance(self.right, Fraction):
            denom = self.right.denominator
            if isinstance(denom, Number) and denom.value == 2:
                rootstr = f"sqrt({self.left})"
            elif isinstance(denom, Number) and denom.value == 3:
                rootstr = f"cbrt({self.left})"
            else:
                rootstr = f"nthroot({self.left}, {denom})"
            if self.right.numerator == Number(1):
                return rootstr
            else:
                return f"({rootstr})^{self.right.numerator}"
        return f"({self.left} {self.operator} {self.right})"

@dataclass
class Fraction(ASTNode):
    """
    Example:
        >>> "5/2" is equivalent to Fraction(Number(5), Number(2)).
    """
    numerator: ASTNode
    denominator: ASTNode

    def __repr__(self):
        return f"({self.numerator} / {self.denominator})"

class UnaryOperator(Enum):
    NEGATION = auto()
    FACTORIAL = auto()
    TRANSPOSE = auto()

# Unary Operation
@dataclass
class UnaryOp(ASTNode):
    """
    Example:
        >>> "-2" is equivalent to UnaryOp(Number(5), UnaryOperator.NEGATION).
    """
    operand: ASTNode
    operator: UnaryOperator

    def __repr__(self):
        match self.operator:
            case UnaryOperator.NEGATION:
                return f"-({self.operand})"
            case UnaryOperator.FACTORIAL:
                return f"({self.operand})!"
            case UnaryOperator.TRANSPOSE:
                return f"Transpose({self.operand})"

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

    def __repr__(self):
        return f"[{", ".join(map(str, self.elements))}]"