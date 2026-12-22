import pytest

from math_engine.ast_nodes import (
    ASTNode,
    Assign,
    Bars,
    BinOp,
    BinOperator,
    Fraction,
    Function,
    FunctionType,
    Matrix,
    Norm,
    Number,
    Root,
    UnaryOp,
    UnaryOperator,
    Variable,
    Vector,
)

def test_valid_basic_nodes():
    n1 = Number(5)
    n2 = Number(3.14)
    var = Variable("x")
    assign = Assign(var, n1)

    assert n1.value == 5
    assert n2.value == 3.14
    assert assign.target == var
    assert assign.value == n1

def test_valid_operations():
    n1 = Number(5)
    n2 = Number(2)

    bin_op = BinOp(n1, BinOperator.ADD, n2)
    frac = Fraction(n1, n2)
    root = Root(Number(3), Number(6))
    unary = UnaryOp(n1, UnaryOperator.NEGATION)
    func = Function(FunctionType.SIN, [Number(0)])

    assert bin_op.operator == "+"
    assert frac.numerator == n1
    assert root.index == Number(3)
    assert unary.operator == UnaryOperator.NEGATION
    assert func.args == [Number(0)]

def test_valid_linear_algebra_nodes():
    v1 = Vector([Number(1), Number(2)])
    v2 = Vector([Number(3), Number(4)])
    mat = Matrix([v1, v2])
    norm = Norm(v1)
    bars = Bars(mat)

    assert len(mat.columns) == 2
    assert norm.operand == v1
    assert bars.operand == mat

@pytest.mark.parametrize(
    "bad_call",
    [
        lambda: Number("5"),  # str instead of int/float
        lambda: Variable(123),  # int instead of str
        lambda: Assign("x", Number(5)),  # str instead of Variable
        lambda: BinOp(5, BinOperator.ADD, Number(2)),  # raw int instead of ASTNode
        lambda: Vector([1, 2]),  # list of ints instead of list[ASTNode]
        lambda: Function(FunctionType.COS, Number(0)),  # ASTNode instead of list[ASTNode]
    ],
)
def test_invalid_types_raise_type_error(bad_call):
    with pytest.raises(TypeError):
        bad_call()