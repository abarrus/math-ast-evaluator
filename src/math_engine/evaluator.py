import math
from collections import defaultdict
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
    # because we don't want to allow an assign in the middle of the expression
    # separating it only allows it to be the main expression
    # (although the Parser should prevent that anyways)
    def run(self, node) -> ASTNode:
        if not isinstance(node, ASTNode):
            raise ValueError(f"node must be an ASTNode, instead was {type(node)}")

        if isinstance(node, Assign):
            return self._assign(node.target.name, node.value)

        return self._eval(node)

    def _assign(self, target: str, value: ASTNode) -> ASTNode:
        evaluated_value = self._eval(value)
        self.env[target] = evaluated_value
        return evaluated_value

    def _eval(self, node) -> ASTNode:
        if isinstance(node, Number) or isinstance(node, Constant):
            return node
        if isinstance(node, BinOp):
            return self._eval_binop(node.left, node.operator, node.right)
        if isinstance(node, Fraction):
            return self._eval_fraction(node.numerator, node.denominator)
        if isinstance(node, UnaryOp):
            return self._eval_unary(node.operand, node.operator)
        if isinstance(node, Bars):
            return self._eval_bars(node.operand)
        if isinstance(node, Variable):
            return self._eval_variable(node.name)
        if isinstance(node, Norm):
            return self._eval_norm(node.operand)
        if isinstance(node, Function):
            return self._eval_function(node.function_type, node.args)
        if isinstance(node, Matrix):
            return self._eval_matrix(node.elements)
        else:
            return node

    def _eval_binop(self, left: ASTNode, operator: BinOperator, right: ASTNode) -> ASTNode:
        n1 = self._eval(left)
        n2 = self._eval(right)
        match operator:
            case BinOperator.ADD:
                return Evaluator._add(n1, n2)
            case BinOperator.MULTIPLY:
                return Evaluator._mult(n1, n2)
            case BinOperator.MOD:
                return Evaluator._mod(n1, n2)
            case BinOperator.POWER:
                return Evaluator._power(n1, n2)
            case _:
                raise ValueError(f"Unknown operator for BinOp: {operator}")

    def _eval_fraction(self, numerator: ASTNode, denominator: ASTNode) -> ASTNode:
        numerator = self._eval(numerator)
        denominator = self._eval(denominator)

        if denominator == Number(1):
            return numerator

        if numerator == Number(0):
            return Number(0)

        if isinstance(numerator, Number) and isinstance(denominator, Number):
            nval = numerator.value
            dval = denominator.value
            if nval % dval == 0:
                return Number(nval // dval)
            common = math.gcd(nval, dval)
            return Fraction(Number(nval // common), Number(dval // common))

        return Fraction(numerator, denominator)

    def _eval_unary(self, operand: ASTNode, operator: UnaryOperator) -> ASTNode:
        evaluated = self._eval(operand)
        if operator == UnaryOperator.NEGATION:
            if isinstance(evaluated, Number):
                return Number(evaluated.value * -1)
            # double negative becomes positive
            elif isinstance(evaluated, UnaryOp) and evaluated.operator == UnaryOperator.NEGATION:
                return evaluated.operand
            
        return UnaryOp(evaluated, operator)

    def _eval_bars(self, operand: ASTNode) -> ASTNode:
        evaluated = self._eval(operand)
        if isinstance(evaluated, Number):
            return Number(abs(evaluated.value))
        elif isinstance(evaluated, UnaryOp) and evaluated.operator == UnaryOperator.NEGATION:
            return self._eval(Bars(evaluated.operand))
        elif isinstance(evaluated, Matrix):
            return self._det(operand)
        return evaluated

    def _get_column_dimension(self, matrix: Matrix) -> int:
        if len(matrix.elements) == 0:
            return 0
        row0 = matrix.elements[0]
        if not isinstance(row0, Matrix):
            # just a vector, make sure none of other elements are Matrices
            for el in matrix.elements:
                if isinstance(el, Matrix):
                    raise ValueError(f"Matrix of improper dimensions: {matrix}")
            return 1
        col_dim = len(row0.elements)
        if col_dim == 1:
            # [[1], [2]] instead of [1, 2]
            # don't deal with this case, just treat it as an error.
            raise ValueError(f"Nested matrix just one element: {matrix}")
        for el in matrix.elements:
            if not isinstance(el, Matrix) or len(el.elements) != col_dim:
                raise ValueError(f"Matrix of improper dimensions: {matrix}")
        return col_dim

    # get a submatrix where the specified row and column is removed.
    # assumes any matrix given is 2x2 or larger
    def _get_submatrix(self, row: int, col: int, matrix: Matrix):
        elements = []
        for index, el in enumerate(matrix.elements):
            if index == row:
                continue
            if not isinstance(el, Matrix):
                raise ValueError(f"Expected Matrix, found {type(el)}")
            cols = el.elements[:col] + el.elements[col+1:]
            elements.append(Matrix(cols) if len(cols) > 1 else cols[0])
        print(f"submatrix: {elements}")
        if len(elements) == 1:
            return Matrix([elements[0]])
        return Matrix(elements)

    def _det(self, matrix: Matrix) -> ASTNode:
        dim = self._get_column_dimension(matrix)

        if dim == 0:
            return 1

        row0 = matrix.elements[0]
        if dim == 1:
            return row0

        result = Number(0)
        sign = 1
        for col, el in enumerate(row0.elements):
            submatrix = self._get_submatrix(0, col, matrix)
            result = result + (Number(sign) * el * self._det(submatrix))
            sign = -sign
        return self._eval(result)

    def _eval_matrix(self, elements: list[ASTNode]) -> Matrix:
        return Matrix([self._eval(elem) for elem in elements])

    def _eval_variable(self, name: str) -> ASTNode:
        if name not in self.env:
            raise ValueError(f"Uninitialized variable: {name}")
        else:
            # shouldn't need to evaluate again
            # since the simplified value is evaluated when SETTING the variable in the first place
            return self.env[name]

    def _eval_norm(self, operand: ASTNode) -> ASTNode:
        evaluated = self._eval(operand)
        if not isinstance(evaluated, Matrix):
            return self._eval_bars(evaluated)
        else:
            radicand = Number(0)
            for node in evaluated.elements:
                radicand = radicand + (node ** Number(2))
            return self._eval(radicand ** (Number(1) / Number(2)))

    def _eval_function(self, function_type: FunctionType, args: list[ASTNode]):
        return Function(function_type, args)

    @staticmethod
    def _add(n1: ASTNode, n2: ASTNode) -> ASTNode:
        if isinstance(n1, Number) and isinstance(n2, Number):
            return Number(n1.value + n2.value)
        n1, n2 = Evaluator._order_operands(n1, n2)
        if n1 == Number(0):
            return n2
        if isinstance(n1, Number) and isinstance(n2, Fraction):
            n1 = Fraction(n1, Number(1))
            # and then the next if block will be true so the calculations finish there
        if isinstance(n1, Fraction) and isinstance(n2, Fraction):
            num1, num2 = n1.numerator, n2.numerator
            denom1, denom2 = n1.denominator, n2.denominator
            combined_numer = (num1 * denom2) + (num2 * denom1)
            combined_denom = denom1 * denom2
            result = combined_numer / combined_denom
            e = Evaluator()
            return e._eval(result)
        else:
            return BinOp(n1, BinOperator.ADD, n2)

    @staticmethod
    def _order_operands(n1: ASTNode, n2: ASTNode) -> ASTNode:
        for node_type in (Number, Fraction, Constant, Norm, Bars, BinOp, UnaryOp, Matrix):
            if isinstance(n1, node_type):
                return (n1, n2)
            if isinstance(n2, node_type):
                return (n2, n1)
        return (n1, n2)

    # assumed to be in a particular order
    @staticmethod
    def _mult(n1: ASTNode, n2: ASTNode) -> ASTNode:
        if isinstance(n1, Number) and isinstance(n2, Number):
            return Number(n1.value * n2.value)
        n1, n2 = Evaluator._order_operands(n1, n2)
        if n1 == Number(0):
            return Number(0)
        if n1 == Number(1):
            return n2
        e = Evaluator()
        frac_eval = lambda frac, other: e._eval(Fraction(other * frac.numerator, frac.denominator))
        if isinstance(n1, Number) and isinstance(n2, Fraction):
            return frac_eval(n2, n1)
        if isinstance(n1, Fraction) and isinstance(n2, Fraction):
            return e._eval((n1.numerator * n2.numerator) / (n1.denominator * n2.denominator))
        if isinstance(n1, Fraction):
            return frac_eval(n1, n2)

    @staticmethod
    def _mod(n1: ASTNode, n2: ASTNode) -> ASTNode:
        if n2 == Number(0):
            raise ValueError("Can't mod by 0")
        if isinstance(n1, Number) and isinstance(n2, Number):
            return Number(n1.value % n2.value)
        if n1 == n2 or n1 == Number(0):
            return Number(0)

    @staticmethod
    def _power(n1: ASTNode, n2: ASTNode) -> ASTNode:
        if n2 == Number(1):
            return n1
        if n2 == Number(0):
            return Number(1)
        if isinstance(n1, Number) and isinstance(n2, Number):
            return Number(n1.value ** n2.value)
        if isinstance(n2, Fraction):
            return Evaluator._power(Evaluator._root(n1, n2.denominator), n2.numerator)
        else:
            return BinOp(n1, BinOperator.POWER, n2)

    @staticmethod
    def _root(radicand: ASTNode, index: ASTNode) -> ASTNode:
        if not isinstance(index, Number):
            return BinOp(radicand, BinOperator.POWER, index)

        mults = Evaluator._pull_out_multiples(radicand, index)
        e = Evaluator()
        multiplier = Number(1)
        for m in mults["multiples"]:
            multiplier = BinOp(multiplier, BinOperator.MULTIPLY, m)
        multiplier = e._eval(multiplier)
        new_radicand = e._eval(mults["pulled_out_node"])
        if multiplier == Number(1):
            if new_radicand == Number(1):
                return Number(1)
            return BinOp(new_radicand, BinOperator.POWER, Fraction(Number(1), index))
        elif new_radicand == Number(1):
            return multiplier
        else:
            return BinOp(multiplier, BinOperator.MULTIPLY, BinOp(new_radicand, BinOperator.POWER, Fraction(Number(1), index)))

    @staticmethod
    def _pull_out_multiples(node: ASTNode, index: Number) -> list[ASTNode]:
        match node:
            case Number(value=v):
                factors = get_prime_factors(v)
                m = 1
                for factor, times in factors.items():
                    while times >= index.value:
                        times -= index.value
                        m *= factor
                return {
                    "multiples": [Number(m)],
                    "pulled_out_node": Number(v//(m**index.value))
                }
            case BinOp(left=left, operator=op, right=right):
                if op == BinOperator.MULTIPLY:
                    n1 = Evaluator._pull_out_multiples(left, index)
                    n2 = Evaluator._pull_out_multiples(right, index)

                    return {
                        "multiples": n1["multiples"] + n2["multiples"],
                        "pulled_out_node": BinOp(n1["pulled_out_node"], BinOperator.MULTIPLY, n2["pulled_out_node"])
                    }
                elif op == BinOperator.POWER and isinstance(right, Number) and right.value >= index.value:
                    m = right.value // index.value
                    leftover = right.value % index.value
                    return {
                        "multiples": [BinOp(left, BinOperator.POWER, m)],
                        "pulled_out_node": BinOp(left, BinOperator.POWER, leftover)
                    }
                else:
                    return {
                        "multiples": [],
                        "pulled_out_node": node
                    }
            case Fraction(numerator=n, denominator=d):
                n1 = Evaluator._pull_out_multiples(n, index)
                return {
                    "multiples": n1["multiples"],
                    "pulled_out_node": Fraction(n1["pulled_out_node"], d)
                }
            case _:
                return {
                    "multiples": [],
                    "pulled_out_node": node
                }

def get_prime_factors(n):
    factors = defaultdict(int)
    
    while n % 2 == 0:
        factors[2] += 1
        n //= 2
        
    divisor = 3
    while divisor * divisor <= n:
        while n % divisor == 0:
            factors[divisor] += 1
            n //= divisor
        divisor += 2
        
    # If n is still greater than 2, the remainder itself is prime
    if n > 2:
        factors[n] += 1
    
    return factors