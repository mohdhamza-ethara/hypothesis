from collections.abc import Callable
from typing import Generic, TypeVar
from hypothesis.internal.conjecture.data import ConjectureData
from hypothesis.internal.conjecture.utils import calc_label_from_callable, combine_labels
from hypothesis.internal.reflection import get_pretty_function_description
from hypothesis.strategies._internal.strategies import RecurT, SearchStrategy, check_strategy
MappedFrom = TypeVar('MappedFrom')
MappedTo = TypeVar('MappedTo')

class FlatMapStrategy(SearchStrategy[MappedTo], Generic[MappedFrom, MappedTo]):

    def __init__(self, base: SearchStrategy[MappedFrom], expand: Callable[[MappedFrom], SearchStrategy[MappedTo]]):
        super().__init__()
        self.base = base
        self.expand = expand

    def calc_is_empty(self, recur: RecurT) -> bool:
        pass

    def calc_label(self) -> int:
        pass

    def __repr__(self) -> str:
        if not hasattr(self, '_cached_repr'):
            self._cached_repr = f'{self.base!r}.flatmap({get_pretty_function_description(self.expand)})'
        return self._cached_repr

    def do_draw(self, data: ConjectureData) -> MappedTo:
        pass

    @property
    def branches(self) -> list[SearchStrategy[MappedTo]]:
        pass