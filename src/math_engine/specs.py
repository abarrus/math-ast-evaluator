from enum import StrEnum
from .ast_nodes import Function, FunctionType, BinOp, BinOperator, Fraction, Number, Constant

TRIG_FUNCS_PATTERN = r"(arc|a)?(cos|sin|tan|csc|sec|cot)"
ROOT_FUNCS_PATTERN = r"sqrt|cbrt|nthroot"
LOG_FUNCS_PATTERN = r"ln|log"

TRIG_FUNCS = [
    "sin", "cos", "tan", "csc", "sec", "cot",
    "asin", "acos", "atan", "acsc", "asec", "acot",
    "arcsin", "arccos", "arctan", "arccsc", "arcsec", "arccot"
]

class FunctionSpec:
    def __init__(self, min_args, max_args, build_node: Callable[[str, list[ASTNode]], ASTNode]):
        if not isinstance(min_args, int) or not isinstance(max_args, int):
            raise ValueError("min_args and max_args must be ints")
        self.min_args = min_args
        self.max_args = max_args
        self.build_node = build_node

    def build(self, name, args):
        if self.accepts(len(args)):
            return self.build_node(name.lower(), args)
        else:
            raise ValueError(f"Expected between {self.min_args} and {self.max_args} for {name}, recieved {len(args)} args")

    def accepts(self, count: int) -> bool:
        return count >= self.min_args and (
            self.max_args is None or count <= self.max_args
        )

def trig_build(name, args):
    # arccos -> acos, etc, so they map to the same FunctionType
    if (name[:3] == "arc"):
        name = "a"+name[3:]
    return Function(FunctionType(name), args)

SPECS = {
    "sqrt": FunctionSpec(1, 1, lambda name, args: BinOp(args[0], BinOperator.POWER, Fraction(Number(1), Number(2)))),
    "cbrt": FunctionSpec(1, 1, lambda name, args: BinOp(args[0], BinOperator.POWER, Fraction(Number(1), Number(3)))),
    "nthroot": FunctionSpec(2, 2, lambda name, args: BinOp(args[0], BinOperator.POWER, Fraction(Number(1), args[1]))),
    "ln": FunctionSpec(1, 1, lambda name, args: Function(FunctionType.LOG, [args[0], Constant("e")])),
    "log": FunctionSpec(1, 2, lambda name, args: Function(FunctionType(name), args if len(args) == 2 else [args[0], Number(10)])),
}
trig_spec = FunctionSpec(1, 1, trig_build)
for fn_name in TRIG_FUNCS:
    SPECS[fn_name] = trig_spec