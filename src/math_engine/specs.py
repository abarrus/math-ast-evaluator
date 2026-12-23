from dataclasses import dataclass

from .ast_nodes import FunctionType

@dataclass(frozen=True)
class FunctionSpec:
    min_args: int
    max_args: int | None = None

    def accepts(self, count: int) -> bool:
        return count >= self.min_args and (
            self.max_args is None or count <= self.max_args
        )

SPEC1 = FunctionSpec(min_args=1, max_args=1)

# for now ALL functions take one argument
# this is what you change later when adding more functions
FUNCTION_SPECS: dict[FunctionType, FunctionSpec] = {
    fn: SPEC1 for fn in FunctionType
}

ROOT_SPECS = {
    "sqrt": SPEC1,
    "cbrt": SPEC1,
    "nthroot": FunctionSpec(2, 2)
}