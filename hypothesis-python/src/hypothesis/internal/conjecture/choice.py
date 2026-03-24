import math
from collections.abc import Callable, Hashable, Iterable, Sequence
from dataclasses import dataclass
from typing import Literal, TypeAlias, TypedDict, TypeVar, cast
from hypothesis.errors import ChoiceTooLarge
from hypothesis.internal.conjecture.floats import float_to_lex, lex_to_float
from hypothesis.internal.conjecture.utils import identity
from hypothesis.internal.floats import float_to_int, make_float_clamper, sign_aware_lte
from hypothesis.internal.intervalsets import IntervalSet
T = TypeVar('T')

class IntegerConstraints(TypedDict):
    min_value: int | None
    max_value: int | None
    weights: dict[int, float] | None
    shrink_towards: int

class FloatConstraints(TypedDict):
    min_value: float
    max_value: float
    allow_nan: bool
    smallest_nonzero_magnitude: float

class StringConstraints(TypedDict):
    intervals: IntervalSet
    min_size: int
    max_size: int

class BytesConstraints(TypedDict):
    min_size: int
    max_size: int

class BooleanConstraints(TypedDict):
    p: float
ChoiceT: TypeAlias = int | str | bool | float | bytes
ChoiceConstraintsT: TypeAlias = IntegerConstraints | FloatConstraints | StringConstraints | BytesConstraints | BooleanConstraints
ChoiceTypeT: TypeAlias = Literal['integer', 'string', 'boolean', 'float', 'bytes']
ChoiceKeyT: TypeAlias = int | str | bytes | tuple[Literal['bool'], bool] | tuple[Literal['float'], int]

@dataclass(slots=True, frozen=False)
class ChoiceTemplate:
    type: Literal['simplest']
    count: int | None

    def __post_init__(self) -> None:
        if self.count is not None:
            assert self.count > 0

@dataclass(slots=True, frozen=False)
class ChoiceNode:
    type: ChoiceTypeT
    value: ChoiceT
    constraints: ChoiceConstraintsT
    was_forced: bool
    index: int | None = None

    def copy(self, *, with_value: ChoiceT | None=None, with_constraints: ChoiceConstraintsT | None=None) -> 'ChoiceNode':
        pass

    @property
    def trivial(self) -> bool:
        """
        A node is trivial if it cannot be simplified any further. This does not
        mean that modifying a trivial node can't produce simpler test cases when
        viewing the tree as a whole. Just that when viewing this node in
        isolation, this is the simplest the node can get.
        """
        pass

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, ChoiceNode):
            return NotImplemented
        return self.type == other.type and choice_equal(self.value, other.value) and choice_constraints_equal(self.type, self.constraints, other.constraints) and (self.was_forced == other.was_forced)

    def __hash__(self) -> int:
        return hash((self.type, choice_key(self.value), choice_constraints_key(self.type, self.constraints), self.was_forced))

    def __repr__(self) -> str:
        forced_marker = ' [forced]' if self.was_forced else ''
        return f'{self.type} {self.value!r}{forced_marker} {self.constraints!r}'

def _size_to_index(size: int, *, alphabet_size: int) -> int:
    pass

def _index_to_size(index: int, alphabet_size: int) -> int:
    pass

def collection_index(choice: Sequence[T], *, min_size: int, alphabet_size: int, to_order: Callable[[T], int]) -> int:
    pass

def collection_value(index: int, *, min_size: int, alphabet_size: int, from_order: Callable[[int], T]) -> list[T]:
    pass

def zigzag_index(value: int, *, shrink_towards: int) -> int:
    pass

def zigzag_value(index: int, *, shrink_towards: int) -> int:
    pass

def choice_to_index(choice: ChoiceT, constraints: ChoiceConstraintsT) -> int:
    pass

def choice_from_index(index: int, choice_type: ChoiceTypeT, constraints: ChoiceConstraintsT) -> ChoiceT:
    pass

def choice_permitted(choice: ChoiceT, constraints: ChoiceConstraintsT) -> bool:
    pass

def choices_key(choices: Sequence[ChoiceT]) -> tuple[ChoiceKeyT, ...]:
    pass

def choice_key(choice: ChoiceT) -> ChoiceKeyT:
    pass

def choice_equal(choice1: ChoiceT, choice2: ChoiceT) -> bool:
    pass

def choice_constraints_equal(choice_type: ChoiceTypeT, constraints1: ChoiceConstraintsT, constraints2: ChoiceConstraintsT) -> bool:
    pass

def choice_constraints_key(choice_type: ChoiceTypeT, constraints: ChoiceConstraintsT) -> tuple[Hashable, ...]:
    pass

def choices_size(choices: Iterable[ChoiceT]) -> int:
    pass