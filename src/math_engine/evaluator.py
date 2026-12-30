import math
from .ast_nodes import (
    ASTNode,
    Assign,
    Bars,
    BinOp,
    BinOperator,
    Constant,
    Fraction,
    Function,
    FunctionType,
    Norm,
    Number,
    UnaryOp,
    UnaryOperator,
    Variable,
    Matrix,
)

class Evaluator:
    def __init__(self):
        # dictionary mapping variable names to their values
        self.env = {}

    """
    Okay say you get 4+7.... BinOp(Number(4), BinOperation.ADD, Number(7))
    You just want to add them. Fuck, man, I am anxious. This is hard.
    """

    # assign goes here
    def run(self, node) -> ASTNode:
        if not isinstance(node, ASTNode):
            raise ValueError(f"node must be an ASTNode, instead was {type(node)}")

        return self._eval(node)

    def _eval(self, node) -> ASTNode:
        if isinstance(node, Number) or isinstance(node, Constant):
            return node
        if isinstance(node, BinOp):
            return self._eval_binop(node)
        if isinstance(node, Fraction):
            return self._eval_fraction(node)
        if isinstance(node, UnaryOp):
            return self._eval_unary(node)
        if isinstance(node, Bars):
            return self._eval_bars(node)
        else:
            return node

    def _eval_binop(self, node: BinOp) -> ASTNode:
        n1 = self._eval(node.left)
        n2 = self._eval(node.right)
        print(f"eval: {BinOp(n1, node.operator, n2)}")
        match node.operator:
            case BinOperator.ADD:
                return Evaluator._add(n1, n2)
            case BinOperator.MULTIPLY:
                return Evaluator._mult(n1, n2)
            case BinOperator.MOD:
                return Evaluator._mod(n1, n2)
            case BinOperator.POWER:
                return Evaluator._power(n1, n2)
            case _:
                raise ValueError(f"Unknown operator for BinOp: {node.operator}")

    def _eval_fraction(self, node: Fraction) -> ASTNode:
        numerator = self._eval(node.numerator)
        denominator = self._eval(node.denominator)

        if denominator == Number(1):
            print(True)
            return numerator

        if isinstance(numerator, Number) and isinstance(denominator, Number):
            nval = numerator.value
            dval = denominator.value
            if nval % dval == 0:
                return Number(nval // dval)
            common = math.gcd(nval, dval)
            return Fraction(Number(nval // common), Number(dval // common))

        return Fraction(numerator, denominator)

    def _eval_unary(self, node: UnaryOp) -> ASTNode:
        operand = self._eval(node.operand)
        if node.operator == UnaryOperator.NEGATION:
            if isinstance(operand, Number):
                return Number(operand.value * -1)
            
        return UnaryOp(operand, node.operator)

    def _eval_bars(self, node: Bars) -> ASTNode:
        operand = self._eval(node.operand)
        if isinstance(operand, Number):
            return Number(abs(operand.value))
        return operand

    @staticmethod
    def _add(n1: ASTNode, n2: ASTNode) -> ASTNode:
        if isinstance(n1, Number) and isinstance(n2, Number):
            return Number(n1.value + n2.value)
        else:
            print(f"n1 is {type(n1)} and n2 is {type(n2)}")
    
    @staticmethod
    def _mult(n1: ASTNode, n2: ASTNode) -> ASTNode:
        if isinstance(n1, Number) and isinstance(n2, Number):
            return Number(n1.value * n2.value)

    @staticmethod
    def _mod(n1: ASTNode, n2: ASTNode) -> ASTNode:
        pass

    @staticmethod
    def _power(n1: ASTNode, n2: ASTNode) -> ASTNode:
        pass