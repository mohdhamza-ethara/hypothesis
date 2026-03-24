import threading
import warnings
from collections.abc import Callable
from contextlib import contextmanager
from hypothesis.errors import HypothesisWarning, InvalidArgument
from hypothesis.internal.reflection import get_pretty_function_description, is_first_param_referenced_in_function, is_identity_function
from hypothesis.internal.validation import check_type
from hypothesis.strategies._internal.strategies import OneOfStrategy, SearchStrategy, check_strategy
from hypothesis.utils.deprecation import note_deprecation

class LimitReached(BaseException):
    pass

class LimitedStrategy(SearchStrategy):

    def __init__(self, strategy):
        super().__init__()
        self.base_strategy = strategy
        self._threadlocal = threading.local()

    @property
    def marker(self):
        pass

    @marker.setter
    def marker(self, value):
        pass

    @property
    def currently_capped(self):
        pass

    @currently_capped.setter
    def currently_capped(self, value):
        pass

    def __repr__(self) -> str:
        return f'LimitedStrategy({self.base_strategy!r})'

    def do_validate(self) -> None:
        pass

    def do_draw(self, data):
        pass

    @contextmanager
    def capped(self, max_templates):
        pass

class RecursiveStrategy(SearchStrategy):

    def __init__(self, base: SearchStrategy, extend: Callable[[SearchStrategy], SearchStrategy], min_leaves: int | None, max_leaves: int):
        super().__init__()
        self.min_leaves = min_leaves
        self.max_leaves = max_leaves
        self.base = base
        self.limited_base = LimitedStrategy(base)
        self.extend = extend
        strategies = [self.limited_base, self.extend(self.limited_base)]
        while 2 ** (len(strategies) - 1) <= max_leaves:
            strategies.append(extend(OneOfStrategy(tuple(strategies))))
        if min_leaves is not None and min_leaves > 1:
            strategies = strategies[1:]
        self.strategy = OneOfStrategy(strategies)

    def __repr__(self) -> str:
        if not hasattr(self, '_cached_repr'):
            self._cached_repr = f'recursive({self.base!r}, {get_pretty_function_description(self.extend)}, min_leaves={self.min_leaves}, max_leaves={self.max_leaves})'
        return self._cached_repr

    def do_validate(self) -> None:
        pass

    def do_draw(self, data):
        pass