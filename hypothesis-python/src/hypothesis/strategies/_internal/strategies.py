import os
import sys
import threading
import warnings
from collections import abc, defaultdict
from collections.abc import Callable, Sequence
from functools import lru_cache
from random import shuffle
from threading import RLock
from typing import TYPE_CHECKING, Any, ClassVar, Generic, Literal, TypeAlias, TypeVar, cast, overload
from hypothesis._settings import HealthCheck, Phase, Verbosity, settings
from hypothesis.control import _current_build_context, current_build_context
from hypothesis.errors import HypothesisException, HypothesisWarning, InvalidArgument, NonInteractiveExampleWarning, UnsatisfiedAssumption
from hypothesis.internal.conjecture import utils as cu
from hypothesis.internal.conjecture.data import ConjectureData
from hypothesis.internal.conjecture.utils import calc_label_from_cls, calc_label_from_hash, calc_label_from_name, combine_labels
from hypothesis.internal.coverage import check_function
from hypothesis.internal.reflection import get_pretty_function_description, is_identity_function
from hypothesis.strategies._internal.utils import defines_strategy
from hypothesis.utils.conventions import UniqueIdentifier
if TYPE_CHECKING:
    Ex = TypeVar('Ex', covariant=True, default=Any)
else:
    Ex = TypeVar('Ex', covariant=True)
T = TypeVar('T')
T3 = TypeVar('T3')
T4 = TypeVar('T4')
T5 = TypeVar('T5')
MappedFrom = TypeVar('MappedFrom')
MappedTo = TypeVar('MappedTo')
RecurT: TypeAlias = Callable[['SearchStrategy'], bool]
calculating = UniqueIdentifier('calculating')
MAPPED_SEARCH_STRATEGY_DO_DRAW_LABEL = calc_label_from_name('another attempted draw in MappedStrategy')
FILTERED_SEARCH_STRATEGY_DO_DRAW_LABEL = calc_label_from_name('single loop iteration in FilteredStrategy')
label_lock = RLock()

def recursive_property(strategy: 'SearchStrategy', name: str, default: object) -> Any:
    """Handle properties which may be mutually recursive among a set of
    strategies.

    These are essentially lazily cached properties, with the ability to set
    an override: If the property has not been explicitly set, we calculate
    it on first access and memoize the result for later.

    The problem is that for properties that depend on each other, a naive
    calculation strategy may hit infinite recursion. Consider for example
    the property is_empty. A strategy defined as x = st.deferred(lambda: x)
    is certainly empty (in order to draw a value from x we would have to
    draw a value from x, for which we would have to draw a value from x,
    ...), but in order to calculate it the naive approach would end up
    calling x.is_empty in order to calculate x.is_empty in order to etc.

    The solution is one of fixed point calculation. We start with a default
    value that is the value of the property in the absence of evidence to
    the contrary, and then update the values of the property for all
    dependent strategies until we reach a fixed point.

    The approach taken roughly follows that in section 4.2 of Adams,
    Michael D., Celeste Hollenbeck, and Matthew Might. "On the complexity
    and performance of parsing with derivatives." ACM SIGPLAN Notices 51.6
    (2016): 224-236.
    """
    pass

class SearchStrategy(Generic[Ex]):
    """A ``SearchStrategy`` tells Hypothesis how to generate that kind of input.

    This class is only part of the public API for use in type annotations, so that
    you can write e.g. ``-> SearchStrategy[Foo]`` for your function which returns
    ``builds(Foo, ...)``.  Do not inherit from or directly instantiate this class.
    """
    __module__: str = 'hypothesis.strategies'
    LABELS: ClassVar[dict[type, int]] = {}
    __label: int | UniqueIdentifier | None = None

    def __init__(self):
        self.validate_called: dict[int, bool] = {}

    def is_currently_empty(self, data: ConjectureData) -> bool:
        """
        Returns whether this strategy is currently empty. Unlike ``empty``,
        which is computed based on static information and cannot change,
        ``is_currently_empty`` may change over time based on choices made
        during the test case.

        This is currently only used for stateful testing, where |Bundle| grows a
        list of values to choose from over the course of a test case.

        ``data`` will only be used for introspection. No values will be drawn
        from it in a way that modifies the choice sequence.
        """
        pass

    @property
    def is_empty(self) -> Any:
        pass

    @property
    def has_reusable_values(self) -> Any:
        pass

    @property
    def is_cacheable(self) -> Any:
        """
        Whether it is safe to hold on to instances of this strategy in a cache.
        See _STRATEGY_CACHE.
        """
        pass

    def calc_is_cacheable(self, recur: RecurT) -> bool:
        pass

    def calc_is_empty(self, recur: RecurT) -> bool:
        pass

    def calc_has_reusable_values(self, recur: RecurT) -> bool:
        pass

    def example(self) -> Ex:
        """Provide an example of the sort of value that this strategy generates.

        This method is designed for use in a REPL, and will raise an error if
        called from inside |@given| or a strategy definition.  For serious use,
        see |@composite| or |st.data|.
        """
        pass

    def map(self, pack: Callable[[Ex], T]) -> 'SearchStrategy[T]':
        """Returns a new strategy which generates a value from this one, and
        then returns ``pack(value)``.  For example, ``integers().map(str)``
        could generate ``str(5)`` == ``"5"``.
        """
        pass

    def flatmap(self, expand: Callable[[Ex], 'SearchStrategy[T]']) -> 'SearchStrategy[T]':
        """Old syntax for a special case of |@composite|:

        .. code-block:: python

            @st.composite
            def flatmap_like(draw, base_strategy, expand):
                value = draw(base_strategy)
                new_strategy = expand(value)
                return draw(new_strategy)

        We find that the greater readability of |@composite| usually outweighs
        the verbosity, with a few exceptions for simple cases or recipes like
        ``from_type(type).flatmap(from_type)`` ("pick a type, get a strategy for
        any instance of that type, and then generate one of those").
        """
        pass

    def filter(self, condition: Callable[[Ex], Any]) -> 'SearchStrategy[Ex]':
        """Returns a new strategy that generates values from this strategy
        which satisfy the provided condition.

        Note that if the condition is too hard to satisfy this might result
        in your tests failing with an Unsatisfiable exception.
        A basic version of the filtering logic would look something like:

        .. code-block:: python

            @st.composite
            def filter_like(draw, strategy, condition):
                for _ in range(3):
                    value = draw(strategy)
                    if condition(value):
                        return value
                assume(False)
        """
        pass

    @property
    def branches(self) -> Sequence['SearchStrategy[Ex]']:
        pass

    def __or__(self, other: 'SearchStrategy[T]') -> 'SearchStrategy[Ex | T]':
        """Return a strategy which produces values by randomly drawing from one
        of this strategy or the other strategy.

        This method is part of the public API.
        """
        if not isinstance(other, SearchStrategy):
            raise ValueError(f'Cannot | a SearchStrategy with {other!r}')
        strategies: list[SearchStrategy] = []
        strategies.extend(self.original_strategies if isinstance(self, OneOfStrategy) else [self])
        strategies.extend(other.original_strategies if isinstance(other, OneOfStrategy) else [other])
        return OneOfStrategy(strategies)

    def __bool__(self) -> bool:
        warnings.warn(f'bool({self!r}) is always True, did you mean to draw a value?', HypothesisWarning, stacklevel=2)
        return True

    def validate(self) -> None:
        """Throw an exception if the strategy is not valid.

        Strategies should implement ``do_validate``, which is called by this
        method. They should not override ``validate``.

        This can happen due to invalid arguments, or lazy construction.
        """
        pass

    @property
    def class_label(self) -> int:
        pass

    @property
    def label(self) -> int:
        pass

    def calc_label(self) -> int:
        pass

    def do_validate(self) -> None:
        pass

    def do_draw(self, data: ConjectureData) -> Ex:
        pass

def _is_hashable(value: object) -> tuple[bool, int | None]:
    pass

def is_hashable(value: object) -> bool:
    pass

class SampledFromStrategy(SearchStrategy[Ex]):
    """A strategy which samples from a set of elements. This is essentially
    equivalent to using a OneOfStrategy over Just strategies but may be more
    efficient and convenient.
    """
    _MAX_FILTER_CALLS: ClassVar[int] = 10000

    def __init__(self, elements: Sequence[Ex], *, force_repr: str | None=None, force_repr_braces: tuple[str, str] | None=None, transformations: tuple[tuple[Literal['filter', 'map'], Callable[[Ex], Any]], ...]=()):
        super().__init__()
        self.elements = cu.check_sample(elements, 'sampled_from')
        assert self.elements
        self.force_repr = force_repr
        self.force_repr_braces = force_repr_braces
        self._transformations = transformations
        self._cached_repr: str | None = None

    def map(self, pack: Callable[[Ex], T]) -> SearchStrategy[T]:
        pass

    def filter(self, condition: Callable[[Ex], Any]) -> SearchStrategy[Ex]:
        pass

    def __repr__(self):
        if self._cached_repr is None:
            rep = get_pretty_function_description
            elements_s = ', '.join((rep(v) for v in self.elements[:512])) + ', ...' if len(self.elements) > 512 else ', '.join((rep(v) for v in self.elements))
            braces = self.force_repr_braces or ('(', ')')
            instance_s = self.force_repr or f'sampled_from({braces[0]}{elements_s}{braces[1]})'
            transforms_s = ''.join((f'.{name}({get_pretty_function_description(f)})' for name, f in self._transformations))
            repr_s = instance_s + transforms_s
            self._cached_repr = repr_s
        return self._cached_repr

    def calc_label(self) -> int:
        pass

    def calc_has_reusable_values(self, recur: RecurT) -> bool:
        pass

    def calc_is_cacheable(self, recur: RecurT) -> bool:
        pass

    def _transform(self, element: Ex) -> Ex | UniqueIdentifier:
        pass

    def do_draw(self, data: ConjectureData) -> Ex:
        pass

    def get_element(self, i: int) -> Ex | UniqueIdentifier:
        pass

    def do_filtered_draw(self, data: ConjectureData) -> Ex | UniqueIdentifier:
        pass

class OneOfStrategy(SearchStrategy[Ex]):
    """Implements a union of strategies. Given a number of strategies this
    generates values which could have come from any of them.

    The conditional distribution draws uniformly at random from some
    non-empty subset of these strategies and then draws from the
    conditional distribution of that strategy.
    """

    def __init__(self, strategies: Sequence[SearchStrategy[Ex]]):
        super().__init__()
        self.original_strategies = tuple(strategies)
        self.__element_strategies: Sequence[SearchStrategy[Ex]] | None = None
        self.__in_branches = False
        self._branches_lock = RLock()

    def calc_is_empty(self, recur: RecurT) -> bool:
        pass

    def calc_has_reusable_values(self, recur: RecurT) -> bool:
        pass

    def calc_is_cacheable(self, recur: RecurT) -> bool:
        pass

    @property
    def element_strategies(self) -> Sequence[SearchStrategy[Ex]]:
        pass

    def calc_label(self) -> int:
        pass

    def do_draw(self, data: ConjectureData) -> Ex:
        pass

    def __repr__(self) -> str:
        return 'one_of({})'.format(', '.join(map(repr, self.original_strategies)))

    def do_validate(self) -> None:
        pass

    @property
    def branches(self) -> Sequence[SearchStrategy[Ex]]:
        pass

    def filter(self, condition: Callable[[Ex], Any]) -> SearchStrategy[Ex]:
        pass

@overload
def one_of(__args: Sequence[SearchStrategy[Ex]]) -> SearchStrategy[Ex]:
    pass

@overload
def one_of(__a1: SearchStrategy[Ex]) -> SearchStrategy[Ex]:
    pass

@overload
def one_of(__a1: SearchStrategy[Ex], __a2: SearchStrategy[T]) -> SearchStrategy[Ex | T]:
    pass

@overload
def one_of(__a1: SearchStrategy[Ex], __a2: SearchStrategy[T], __a3: SearchStrategy[T3]) -> SearchStrategy[Ex | T | T3]:
    pass

@overload
def one_of(__a1: SearchStrategy[Ex], __a2: SearchStrategy[T], __a3: SearchStrategy[T3], __a4: SearchStrategy[T4]) -> SearchStrategy[Ex | T | T3 | T4]:
    pass

@overload
def one_of(__a1: SearchStrategy[Ex], __a2: SearchStrategy[T], __a3: SearchStrategy[T3], __a4: SearchStrategy[T4], __a5: SearchStrategy[T5]) -> SearchStrategy[Ex | T | T3 | T4 | T5]:
    pass

@overload
def one_of(*args: SearchStrategy[Any]) -> SearchStrategy[Any]:
    pass

@defines_strategy(eager=True)
def one_of(*args: Sequence[SearchStrategy[Any]] | SearchStrategy[Any]) -> SearchStrategy[Any]:
    """Return a strategy which generates values from any of the argument
    strategies.

    This may be called with one iterable argument instead of multiple
    strategy arguments, in which case ``one_of(x)`` and ``one_of(*x)`` are
    equivalent.

    Examples from this strategy will generally shrink to ones that come from
    strategies earlier in the list, then shrink according to behaviour of the
    strategy that produced them. In order to get good shrinking behaviour,
    try to put simpler strategies first. e.g. ``one_of(none(), text())`` is
    better than ``one_of(text(), none())``.

    This is especially important when using recursive strategies. e.g.
    ``x = st.deferred(lambda: st.none() | st.tuples(x, x))`` will shrink well,
    but ``x = st.deferred(lambda: st.tuples(x, x) | st.none())`` will shrink
    very badly indeed.
    """
    pass

class MappedStrategy(SearchStrategy[MappedTo], Generic[MappedFrom, MappedTo]):
    """A strategy which is defined purely by conversion to and from another
    strategy.

    Its parameter and distribution come from that other strategy.
    """

    def __init__(self, strategy: SearchStrategy[MappedFrom], pack: Callable[[MappedFrom], MappedTo]) -> None:
        super().__init__()
        self.mapped_strategy = strategy
        self.pack = pack

    def calc_is_empty(self, recur: RecurT) -> bool:
        pass

    def calc_is_cacheable(self, recur: RecurT) -> bool:
        pass

    def __repr__(self) -> str:
        if not hasattr(self, '_cached_repr'):
            self._cached_repr = f'{self.mapped_strategy!r}.map({get_pretty_function_description(self.pack)})'
        return self._cached_repr

    def do_validate(self) -> None:
        pass

    def do_draw(self, data: ConjectureData) -> MappedTo:
        pass

    @property
    def branches(self) -> Sequence[SearchStrategy[MappedTo]]:
        pass

    def filter(self, condition: Callable[[MappedTo], Any]) -> 'SearchStrategy[MappedTo]':
        pass

@lru_cache
def _list_strategy_type() -> Any:
    pass

def _collection_ish_functions() -> Sequence[Any]:
    pass
filter_not_satisfied = UniqueIdentifier('filter not satisfied')

class FilteredStrategy(SearchStrategy[Ex]):

    def __init__(self, strategy: SearchStrategy[Ex], conditions: tuple[Callable[[Ex], Any], ...]):
        super().__init__()
        if isinstance(strategy, FilteredStrategy):
            self.flat_conditions: tuple[Callable[[Ex], Any], ...] = strategy.flat_conditions + conditions
            self.filtered_strategy: SearchStrategy[Ex] = strategy.filtered_strategy
        else:
            self.flat_conditions = conditions
            self.filtered_strategy = strategy
        assert isinstance(self.flat_conditions, tuple)
        assert not isinstance(self.filtered_strategy, FilteredStrategy)
        self.__condition: Callable[[Ex], Any] | None = None

    def calc_is_empty(self, recur: RecurT) -> bool:
        pass

    def calc_is_cacheable(self, recur: RecurT) -> bool:
        pass

    def __repr__(self) -> str:
        if not hasattr(self, '_cached_repr'):
            self._cached_repr = '{!r}{}'.format(self.filtered_strategy, ''.join((f'.filter({get_pretty_function_description(cond)})' for cond in self.flat_conditions)))
        return self._cached_repr

    def do_validate(self) -> None:
        pass

    def filter(self, condition: Callable[[Ex], Any]) -> 'FilteredStrategy[Ex]':
        pass

    @property
    def condition(self) -> Callable[[Ex], Any]:
        pass

    def do_draw(self, data: ConjectureData) -> Ex:
        pass

    def do_filtered_draw(self, data: ConjectureData) -> Ex | UniqueIdentifier:
        pass

    @property
    def branches(self) -> Sequence[SearchStrategy[Ex]]:
        pass

@check_function
def check_strategy(arg: object, name: str='') -> None:
    pass