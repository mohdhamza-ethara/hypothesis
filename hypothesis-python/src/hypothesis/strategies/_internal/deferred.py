import inspect
from collections.abc import Callable, Sequence
from hypothesis.configuration import check_sideeffect_during_initialization
from hypothesis.errors import InvalidArgument
from hypothesis.internal.conjecture.data import ConjectureData
from hypothesis.internal.reflection import get_pretty_function_description
from hypothesis.strategies._internal.strategies import Ex, RecurT, SearchStrategy, check_strategy

class DeferredStrategy(SearchStrategy[Ex]):
    """A strategy which may be used before it is fully defined."""

    def __init__(self, definition: Callable[[], SearchStrategy[Ex]]):
        super().__init__()
        self.__wrapped_strategy: SearchStrategy[Ex] | None = None
        self.__in_repr: bool = False
        self.__definition: Callable[[], SearchStrategy[Ex]] | None = definition

    @property
    def wrapped_strategy(self) -> SearchStrategy[Ex]:
        pass

    @property
    def branches(self) -> Sequence[SearchStrategy[Ex]]:
        pass

    def calc_label(self) -> int:
        """Deferred strategies don't have a calculated label, because we would
        end up having to calculate the fixed point of some hash function in
        order to calculate it when they recursively refer to themself!

        The label for the wrapped strategy will still appear because it
        will be passed to draw.
        """
        pass

    def calc_is_empty(self, recur: RecurT) -> bool:
        pass

    def calc_has_reusable_values(self, recur: RecurT) -> bool:
        pass

    def __repr__(self) -> str:
        if self.__wrapped_strategy is not None:
            if self.__in_repr:
                return f'(deferred@{id(self)!r})'
            try:
                self.__in_repr = True
                return repr(self.__wrapped_strategy)
            finally:
                self.__in_repr = False
        else:
            description = get_pretty_function_description(self.__definition)
            return f'deferred({description})'

    def do_draw(self, data: ConjectureData) -> Ex:
        pass