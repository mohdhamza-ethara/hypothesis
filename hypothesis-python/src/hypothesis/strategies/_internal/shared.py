import warnings
from collections.abc import Hashable
from typing import Any
from hypothesis.errors import HypothesisWarning
from hypothesis.internal.conjecture.data import ConjectureData
from hypothesis.strategies._internal import SearchStrategy
from hypothesis.strategies._internal.strategies import Ex

class SharedStrategy(SearchStrategy[Ex]):

    def __init__(self, base: SearchStrategy[Ex], key: Hashable | None=None):
        super().__init__()
        self.key = key
        self.base = base

    def __repr__(self) -> str:
        if self.key is not None:
            return f'shared({self.base!r}, key={self.key!r})'
        else:
            return f'shared({self.base!r})'

    def calc_label(self) -> int:
        pass

    def do_draw(self, data: ConjectureData) -> Any:
        pass