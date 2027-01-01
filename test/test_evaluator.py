import pytest

from math_engine.ast_nodes import (
    Assign,
    Bars,
    BinOp,
    BinOperator,
    Fraction,
    Function,
    FunctionType,
    Matrix,
    Norm,
    Constant,
    Number,
    Variable,
    UnaryOp, UnaryOperator
)
from math_engine.evaluator import Evaluator

@pytest.mark.parametrize(
    "input_ast,expected_ast_result",
    [
        # Fraction - keep the same if can't be simplified
        (
            Fraction(Number(3), Number(5)),
            Fraction(Number(3), Number(5))
        ),
        # Fraction - simplify to a Number
        (
            Fraction(Number(4), Number(2)),
            Number(2)
        ),
        # Fraction - simplify to a Fraction
        (
            Fraction(Number(10), Number(20)),
            Fraction(Number(1), Number(2))
        )
    ]
)
def test_fraction(input_ast, expected_ast_result):
    evaluator = Evaluator()
    result = evaluator.run(input_ast)
    assert result == expected_ast_result

@pytest.mark.parametrize(
    "input_ast,expected_ast_result",
    [
        # Root - keep the same if can't be simplified (sqrt and cbrt versions)
        (
            BinOp(Number(5), BinOperator.POWER, Fraction(Number(1), Number(2))),
            BinOp(Number(5), BinOperator.POWER, Fraction(Number(1), Number(2))),
        ),
        (
            BinOp(Number(5), BinOperator.POWER, Fraction(Number(1), Number(3))),
            BinOp(Number(5), BinOperator.POWER, Fraction(Number(1), Number(3))),
        ),
        # Root - evaluate if evaluates to a whole number (sqrt and cbrt versions)
        (
            BinOp(Number(9), BinOperator.POWER, Fraction(Number(1), Number(2))),
            Number(3),
        ),
        (
            BinOp(Number(27), BinOperator.POWER, Fraction(Number(1), Number(3))),
            Number(3),
        ),
        # Root - simplify (sqrt and cbrt versions)
        # sqrt(75) = 5 * sqrt(3)
        (
            BinOp(Number(75), BinOperator.POWER, Fraction(Number(1), Number(2))),
            BinOp(Number(5), BinOperator.MULTIPLY, BinOp(Number(3), BinOperator.POWER, Fraction(Number(1), Number(2)))),
        ),
        # cbrt(54) = 3 * cbrt(2)
        (
            BinOp(Number(54), BinOperator.POWER, Fraction(Number(1), Number(3))),
            BinOp(Number(3), BinOperator.MULTIPLY, BinOp(Number(2), BinOperator.POWER, Fraction(Number(1), Number(3)))),
        )
    ]
)
def test_root(input_ast, expected_ast_result):
    evaluator = Evaluator()
    result = evaluator.run(input_ast)
    assert result == expected_ast_result

@pytest.mark.parametrize(
    "input_ast,expected_ast_result",
    [
        # Number - stays the same
        (
            Number(5),
            Number(5)
        ),
        # Constant - stays the same
        (
            Constant('pi'),
            Constant('pi'),
        )
    ]
)
def test_number_and_constant(input_ast, expected_ast_result):
    evaluator = Evaluator()
    result = evaluator.run(input_ast)
    assert result == expected_ast_result

@pytest.mark.parametrize(
    "input_ast,expected_ast_result",
    [
        # ||[1,2]|| = sqrt(5)
        (
            Norm(Matrix([Number(1), Number(2)])),
            BinOp(Number(5), BinOperator.POWER, Fraction(Number(1), Number(2)))
        )
    ]
)
def test_norm(input_ast, expected_ast_result):
    evaluator = Evaluator()
    result = evaluator.run(input_ast)
    assert result == expected_ast_result

@pytest.mark.parametrize(
    "input_ast,expected_ast_result",
    [
        # abs(-5) = 5
        (
            Bars(Number(-5)),
            Number(5)
        ),
        # abs(-cos(5)) = cos(5)
        (
            Bars(UnaryOp(Function(FunctionType.COS, [Number(5)]), UnaryOperator.NEGATION)),
            Function(FunctionType.COS, [Number(5)])
        ),
        # abs(cos(141)) = abs(cos(141)) (unchanged)
        (
            Bars(Function(FunctionType.COS, [Number(141)])),
            Function(FunctionType.COS, [Number(141)])
        )
    ]
)
def test_bars_absolute_value(input_ast, expected_ast_result):
    evaluator = Evaluator()
    result = evaluator.run(input_ast)
    assert result == expected_ast_result


@pytest.mark.parametrize(
    "input_ast,expected_ast_result",
    [
        # 2x2 matrix
        (
            Bars(Matrix([Matrix([Number(4), Number(6)]), Matrix([Number(3), Number(8)])])),
            Number(14)
        ),
        # 3x3 matrix
        (
            Bars(Matrix([Matrix([Number(2), Number(3), Number(1)]), Matrix([Number(4), Number(1), Number(5)]), Matrix([Number(6), Number(2), Number(0)])])),
            Number(72)
        )
    ]
)
def test_bars_determinant(input_ast, expected_ast_result):
    evaluator = Evaluator()
    result = evaluator.run(input_ast)
    assert result == expected_ast_result

@pytest.mark.parametrize(
    "input_ast",
    [
        # malformed matrix
        # [ 4, 6 ]
        # [ 3,   ]
        (
            Bars(Matrix([Matrix([Number(4), Number(6)]), Matrix([Number(3)])])),
        ),
        # not square (just a vector)
        (
            Bars(Matrix([Number(2), Number(3), Number(1)])),
        )
    ]
)
def test_bars_determinant_raises(input_ast):
    evaluator = Evaluator()
    
    with pytest.raises(ValueError):
        evaluator.run(input_ast)

@pytest.mark.parametrize(
    "input_ast,expected_ast_result",
    [
        # regular Number addition
        (
            BinOp(Number(2), BinOperator.ADD, Number(5)),
            Number(7)
        ),
        # regular Number subtraction
        (
            BinOp(Number(2), BinOperator.ADD, UnaryOp(Number(5), UnaryOperator.NEGATION)),
            Number(-3)
        ),
        # add Number to Fraction
        (
            BinOp(Number(2), BinOperator.ADD, Fraction(Number(1), Number(2))),
            Fraction(Number(5), Number(2))
        ),
        # add Fraction to Fraction
        (
            BinOp(Fraction(Number(3), Number(2)), BinOperator.ADD, Fraction(Number(1), Number(2))),
            Number(2)
        ),
        (
            BinOp(Fraction(Number(3), Number(19)), BinOperator.ADD, Fraction(Number(2), Number(19))),
            Fraction(Number(5), Number(19))
        ),
        (
            BinOp(Fraction(Number(1), Number(2)), BinOperator.ADD, Fraction(Number(2), Number(5))),
            Fraction(Number(9), Number(10))
        ),
        (
            BinOp(Fraction(Number(1), Number(2)), BinOperator.ADD, Fraction(Number(3), Number(10))),
            Fraction(Number(4), Number(5))
        ),
    ]
)
def test_bin_op_add_subtract(input_ast, expected_ast_result):
    evaluator = Evaluator()
    result = evaluator.run(input_ast)
    assert result == expected_ast_result

@pytest.mark.parametrize(
    "input_ast,expected_ast_result",
    [
        # functions that can be evaluated
        (
            Function(FunctionType.COS, [Constant('pi')]),
            Number(-1)
        ),
        (
            Function(FunctionType.COS, [BinOp(Number(2), BinOperator.MULTIPLY, Constant('pi'))]),
            Number(-1)
        ),
        (
            Function(FunctionType.COS, [Fraction(Constant('pi'), Number(2))]),
            Number(0)
        ),
        # functions that can NOT be cleanly evaluated
        (
            Function(FunctionType.SIN, [Number(50)]),
            Function(FunctionType.SIN, [Number(50)])
        )
    ]
)
def test_function_trig(input_ast, expected_ast_result):
    evaluator = Evaluator()
    result = evaluator.run(input_ast)
    assert result == expected_ast_result

@pytest.mark.parametrize(
    "input_ast,expected_ast_result",
    [
        # Zeros times function
        (
            BinOp(Number(0), BinOperator.MULTIPLY, Function(FunctionType.ACOS, [Number(6)])),
            Number(0)
        ),
        (
            BinOp(Function(FunctionType.ACOS, [Number(6)]), BinOperator.MULTIPLY, Number(0)),
            Number(0)
        ),
        # Zero added to unsimplifiable root
        (
            BinOp(
                Number(0),
                BinOperator.ADD,
                BinOp(Number(5), BinOperator.POWER, Fraction(Number(1), Number(2)))),
            BinOp(Number(5), BinOperator.POWER, Fraction(Number(1), Number(2)))
        ),
        (
            BinOp(
                BinOp(Number(5), BinOperator.POWER, Fraction(Number(1), Number(2))), # sqrt(5)
                BinOperator.ADD,
                Number(0)
            ),
            BinOp(Number(5), BinOperator.POWER, Fraction(Number(1), Number(2)))
        ),
        # Zero times fraction
        (
            BinOp(Number(0), BinOperator.MULTIPLY, Fraction(Number(5), Number(3))),
            Number(0)
        ),
        # Fraction with zero as numerator
        (
            Fraction(Number(0), Number(6)),
            Number(0)
        ),
        # Unsimplifiable things to the power of 0 = 1
        (
            BinOp(
                BinOp(Number(5), BinOperator.POWER, Fraction(Number(1), Number(2))),
                BinOperator.POWER,
                Number(0)
            ),
            Number(1)
        )
    ]
)
def test_zeros(input_ast, expected_ast_result):
    evaluator = Evaluator()
    result = evaluator.run(input_ast)
    assert result == expected_ast_result

def test_zero_denominator_raises():
    evaluator = Evaluator()
    input_ast = Fraction(Number(4), Number(0))
    with pytest.raises(ZeroDivisionError):
        result = evaluator.run(input_ast)

@pytest.mark.parametrize(
    "input_ast,expected_ast_result",
    [
        # Unsimplifiable things times 1 = the unsimplifiable thing
        (
            BinOp(Number(1), BinOperator.MULTIPLY, Function(FunctionType.ACOS, [Number(6)])),
            Function(FunctionType.ACOS, [Number(6)])
        ),
        (
            BinOp(Function(FunctionType.ACOS, [Number(6)]), BinOperator.MULTIPLY, Number(1)),
            Function(FunctionType.ACOS, [Number(6)])
        ),
        # fraction w/ 1 in denominator = the numerator
        (
            Fraction(Function(FunctionType.ACOS, [Number(6)]), Number(1)),
            Function(FunctionType.ACOS, [Number(6)])
        ),
        # Unsimplifiable things to the power of 1 = the unsimplifiable thing
        (
            BinOp(
                Function(FunctionType.ACOS, [Number(6)]),
                BinOperator.POWER,
                Number(1)
            ),
            Function(FunctionType.ACOS, [Number(6)])
        )
    ]
)
def test_ones(input_ast, expected_ast_result):
    evaluator = Evaluator()
    result = evaluator.run(input_ast)
    assert result == expected_ast_result

def test_assign():
    evaluator = Evaluator()
    result = evaluator.run(Assign(Variable("x"), BinOp(Number(5), BinOperator.ADD, Number(2))))
    assert result == Number(7)
    result = evaluator.run(Variable("x"))
    assert result == Number(7)
    result = evaluator.run(BinOp(Number(2), BinOperator.MULTIPLY, Variable("x")))
    assert result == Number(14)
    # Make sure it didn't change the value of x just because we used x
    result = evaluator.run(Variable("x"))
    assert result == Number(7)
    # Make sure you can change the value of x after instantiating
    result = evaluator.run(Assign(Variable("x"), BinOp(Number(2), BinOperator.MULTIPLY, Variable("x"))))
    assert result == Number(14)
    result = evaluator.run(Variable("x"))
    assert result == Number(14)
    with pytest.raises(ValueError):
        evaluator.run(Variable("y"))

@pytest.mark.parametrize(
    "input_ast,expected_ast_result",
    [
        # basic remainder
        pytest.param(
            BinOp(Number(7), BinOperator.MOD, Number(3)),
            Number(1),
            id="basic_remainder",
        ),
        pytest.param(
            BinOp(Number(10), BinOperator.MOD, Number(4)),
            Number(2),
            id="basic_remainder_even",
        ),
        # dividend smaller than divisor
        pytest.param(
            BinOp(Number(2), BinOperator.MOD, Number(5)),
            Number(2),
            id="dividend_lt_divisor",
        ),
        pytest.param(
            BinOp(Fraction(Number(1), Number(2)), BinOperator.MOD, Number(3)),
            Fraction(Number(1), Number(2)),
            id="fraction_dividend_lt_divisor",
        ),
        # mod self is always 0 (for anything nonzero)
        pytest.param(
            BinOp(Number(5), BinOperator.MOD, Number(5)),
            Number(0),
            id="number_mod_self",
        ),
        pytest.param(
            BinOp(
                Function(FunctionType.SIN, [Number(50)]),
                BinOperator.MOD,
                Function(FunctionType.SIN, [Number(50)]),
            ),
            Number(0),
            id="func_mod_self",
        ),
        # 0 mod anything nonzero = 0
        pytest.param(
            BinOp(Number(0), BinOperator.MOD, Number(5)),
            Number(0),
            id="zero_mod_number",
        ),
        pytest.param(
            BinOp(Number(0), BinOperator.MOD, Fraction(Number(3), Number(2))),
            Number(0),
            id="zero_mod_fraction",
        ),
        # it's disagreed upon how to deal w/ negative mod.
        # I decided to use the floored modulo where the result takes the sign of the divisor.
        # because that's what Python uses
        pytest.param(
            BinOp(Number(-7), BinOperator.MOD, Number(3)),
            Number(2),  # -7 % 3 == 2
            id="floored_neg_dividend_pos_divisor",
        ),
        pytest.param(
            BinOp(Number(7), BinOperator.MOD, Number(-3)),
            Number(-2),  # 7 % -3 == -2 (was 1 in Euclidean)
            id="floored_pos_dividend_neg_divisor",
        ),
        pytest.param(
            BinOp(Number(-7), BinOperator.MOD, Number(-3)),
            Number(-1),  # -7 % -3 == -1 (was 1 in Euclidean)
            id="floored_neg_dividend_neg_divisor",
        ),
        pytest.param(
            BinOp(Number(-2), BinOperator.MOD, Number(5)),
            Number(3),  # -2 % 5 == 3
            id="floored_neg_lt_divisor",
        ),
    ]
)
def test_modulus(input_ast, expected_ast_result):
    evaluator = Evaluator()
    result = evaluator.run(input_ast)
    assert result == expected_ast_result

def test_mod_zero_raises():
    evaluator = Evaluator()
    input_ast = BinOp(Number(0), BinOperator.MOD, Number(0))
    with pytest.raises(ValueError):
        evaluator.run(input_ast)
    input_ast = BinOp(Number(5), BinOperator.MOD, Number(0))
    with pytest.raises(ValueError):
        evaluator.run(input_ast)