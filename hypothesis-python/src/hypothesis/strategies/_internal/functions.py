from weakref import WeakKeyDictionary
from hypothesis.control import note, should_note
from hypothesis.errors import InvalidState
from hypothesis.internal.reflection import convert_positional_arguments, nicerepr, proxies, repr_call
from hypothesis.strategies._internal.strategies import RecurT, SearchStrategy

class FunctionStrategy(SearchStrategy):

    def __init__(self, like, returns, pure):
        super().__init__()
        self.like = like
        self.returns = returns
        self.pure = pure
        self._cache = WeakKeyDictionary()

    def calc_is_empty(self, recur: RecurT) -> bool:
        pass

    def do_draw(self, data):
        pass