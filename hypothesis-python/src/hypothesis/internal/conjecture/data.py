import math
import time
from collections import defaultdict
from collections.abc import Hashable, Iterable, Iterator, Sequence
from dataclasses import dataclass, field
from enum import IntEnum
from functools import cached_property
from random import Random
from typing import TYPE_CHECKING, Any, Literal, NoReturn, TypeAlias, TypeVar, cast, overload
from hypothesis.errors import CannotProceedScopeT, ChoiceTooLarge, Frozen, InvalidArgument, StopTest
from hypothesis.internal.cache import LRUCache
from hypothesis.internal.compat import add_note
from hypothesis.internal.conjecture.choice import BooleanConstraints, BytesConstraints, ChoiceConstraintsT, ChoiceNode, ChoiceT, ChoiceTemplate, ChoiceTypeT, FloatConstraints, IntegerConstraints, StringConstraints, choice_constraints_key, choice_from_index, choice_permitted, choices_size
from hypothesis.internal.conjecture.junkdrawer import IntList, gc_cumulative_time
from hypothesis.internal.conjecture.providers import COLLECTION_DEFAULT_MAX_SIZE, HypothesisProvider, PrimitiveProvider
from hypothesis.internal.conjecture.utils import calc_label_from_name
from hypothesis.internal.escalation import InterestingOrigin
from hypothesis.internal.floats import SMALLEST_SUBNORMAL, float_to_int, int_to_float, sign_aware_lte
from hypothesis.internal.intervalsets import IntervalSet
from hypothesis.internal.observability import PredicateCounts
from hypothesis.reporting import debug_report
from hypothesis.utils.conventions import not_set
from hypothesis.utils.deprecation import note_deprecation
from hypothesis.utils.threading import ThreadLocal
if TYPE_CHECKING:
    from hypothesis.strategies import SearchStrategy
    from hypothesis.strategies._internal.core import DataObject
    from hypothesis.strategies._internal.random import RandomState
    from hypothesis.strategies._internal.strategies import Ex

def __getattr__(name: str) -> Any:
    if name == 'AVAILABLE_PROVIDERS':
        from hypothesis.internal.conjecture.providers import AVAILABLE_PROVIDERS
        note_deprecation('hypothesis.internal.conjecture.data.AVAILABLE_PROVIDERS has been moved to hypothesis.internal.conjecture.providers.AVAILABLE_PROVIDERS.', since='2025-01-25', has_codemod=False, stacklevel=1)
        return AVAILABLE_PROVIDERS
    raise AttributeError(f"Module 'hypothesis.internal.conjecture.data' has no attribute {name}")
T = TypeVar('T')
TargetObservations = dict[str, int | float]
MisalignedAt: TypeAlias = tuple[int, ChoiceTypeT, ChoiceConstraintsT, ChoiceT | None]
TOP_LABEL = calc_label_from_name('top')
MAX_DEPTH = 100
threadlocal = ThreadLocal(global_test_counter=int)

class Status(IntEnum):
    OVERRUN = 0
    INVALID = 1
    VALID = 2
    INTERESTING = 3

    def __repr__(self) -> str:
        return f'Status.{self.name}'

@dataclass(slots=True, frozen=True)
class StructuralCoverageTag:
    label: int
STRUCTURAL_COVERAGE_CACHE: dict[int, StructuralCoverageTag] = {}

def structural_coverage(label: int) -> StructuralCoverageTag:
    pass
POOLED_CONSTRAINTS_CACHE: LRUCache[tuple[Any, ...], ChoiceConstraintsT] = LRUCache(4096)

class Span:
    """A span tracks the hierarchical structure of choices within a single test run.

    Spans are created to mark regions of the choice sequence that are
    logically related to each other. For instance, Hypothesis tracks:
    - A single top-level span for the entire choice sequence
    - A span for the choices made by each strategy
    - Some strategies define additional spans within their choices. For instance,
      st.lists() tracks the "should add another element" choice and the "add
      another element" choices as separate spans.

    Spans provide useful information to the shrinker, mutator, targeted PBT,
    and other subsystems of Hypothesis.

    Rather than store each ``Span`` as a rich object, it is actually
    just an index into the ``Spans`` class defined below. This has two
    purposes: Firstly, for most properties of spans we will never need
    to allocate storage at all, because most properties are not used on
    most spans. Secondly, by storing the spans as compact lists
    of integers, we save a considerable amount of space compared to
    Python's normal object size.

    This does have the downside that it increases the amount of allocation
    we do, and slows things down as a result, in some usage patterns because
    we repeatedly allocate the same Span or int objects, but it will
    often dramatically reduce our memory usage, so is worth it.
    """
    __slots__ = ('index', 'owner')

    def __init__(self, owner: 'Spans', index: int) -> None:
        self.owner = owner
        self.index = index

    def __eq__(self, other: object) -> bool:
        if self is other:
            return True
        if not isinstance(other, Span):
            return NotImplemented
        return self.owner is other.owner and self.index == other.index

    def __ne__(self, other: object) -> bool:
        if self is other:
            return False
        if not isinstance(other, Span):
            return NotImplemented
        return self.owner is not other.owner or self.index != other.index

    def __repr__(self) -> str:
        return f'spans[{self.index}]'

    @property
    def label(self) -> int:
        """A label is an opaque value that associates each span with its
        approximate origin, such as a particular strategy class or a particular
        kind of draw."""
        pass

    @property
    def parent(self) -> int | None:
        """The index of the span that this one is nested directly within."""
        pass

    @property
    def start(self) -> int:
        pass

    @property
    def end(self) -> int:
        pass

    @property
    def depth(self) -> int:
        """
        Depth of this span in the span tree. The top-level span has a depth of 0.
        """
        pass

    @property
    def discarded(self) -> bool:
        """True if this is span's ``stop_span`` call had ``discard`` set to
        ``True``. This means we believe that the shrinker should be able to delete
        this span completely, without affecting the value produced by its enclosing
        strategy. Typically set when a rejection sampler decides to reject a
        generated value and try again."""
        pass

    @property
    def choice_count(self) -> int:
        """The number of choices in this span."""
        pass

    @property
    def children(self) -> 'list[Span]':
        """The list of all spans with this as a parent, in increasing index
        order."""
        pass

class SpanProperty:
    """There are many properties of spans that we calculate by
    essentially rerunning the test case multiple times based on the
    calls which we record in SpanProperty.

    This class defines a visitor, subclasses of which can be used
    to calculate these properties.
    """

    def __init__(self, spans: 'Spans'):
        self.span_stack: list[int] = []
        self.spans = spans
        self.span_count = 0
        self.choice_count = 0

    def run(self) -> Any:
        """Rerun the test case with this visitor and return the
        results of ``self.finish()``."""
        pass

    def __push(self, label_index: int) -> None:
        pass

    def __pop(self, *, discarded: bool) -> None:
        pass

    def start_span(self, i: int, label_index: int) -> None:
        """Called at the start of each span, with ``i`` the
        index of the span and ``label_index`` the index of
        its label in ``self.spans.labels``."""
        pass

    def stop_span(self, i: int, *, discarded: bool) -> None:
        """Called at the end of each span, with ``i`` the
        index of the span and ``discarded`` being ``True`` if ``stop_span``
        was called with ``discard=True``."""
        pass

    def finish(self) -> Any:
        pass

class TrailType(IntEnum):
    STOP_SPAN_DISCARD = 1
    STOP_SPAN_NO_DISCARD = 2
    CHOICE = 3

class SpanRecord:
    """Records the series of ``start_span``, ``stop_span``, and
    ``draw_bits`` calls so that these may be stored in ``Spans`` and
    replayed when we need to know about the structure of individual
    ``Span`` objects.

    Note that there is significant similarity between this class and
    ``DataObserver``, and the plan is to eventually unify them, but
    they currently have slightly different functions and implementations.
    """

    def __init__(self) -> None:
        self.labels: list[int] = []
        self.__index_of_labels: dict[int, int] | None = {}
        self.trail = IntList()
        self.nodes: list[ChoiceNode] = []

    def freeze(self) -> None:
        pass

    def record_choice(self) -> None:
        pass

    def start_span(self, label: int) -> None:
        pass

    def stop_span(self, *, discard: bool) -> None:
        pass

class _starts_and_ends(SpanProperty):

    def __init__(self, spans: 'Spans') -> None:
        super().__init__(spans)
        self.starts = IntList.of_length(len(self.spans))
        self.ends = IntList.of_length(len(self.spans))

    def start_span(self, i: int, label_index: int) -> None:
        pass

    def stop_span(self, i: int, *, discarded: bool) -> None:
        pass

    def finish(self) -> tuple[IntList, IntList]:
        pass

class _discarded(SpanProperty):

    def __init__(self, spans: 'Spans') -> None:
        super().__init__(spans)
        self.result: set[int] = set()

    def finish(self) -> frozenset[int]:
        pass

    def stop_span(self, i: int, *, discarded: bool) -> None:
        pass

class _parentage(SpanProperty):

    def __init__(self, spans: 'Spans') -> None:
        super().__init__(spans)
        self.result = IntList.of_length(len(self.spans))

    def stop_span(self, i: int, *, discarded: bool) -> None:
        pass

    def finish(self) -> IntList:
        pass

class _depths(SpanProperty):

    def __init__(self, spans: 'Spans') -> None:
        super().__init__(spans)
        self.result = IntList.of_length(len(self.spans))

    def start_span(self, i: int, label_index: int) -> None:
        pass

    def finish(self) -> IntList:
        pass

class _label_indices(SpanProperty):

    def __init__(self, spans: 'Spans') -> None:
        super().__init__(spans)
        self.result = IntList.of_length(len(self.spans))

    def start_span(self, i: int, label_index: int) -> None:
        pass

    def finish(self) -> IntList:
        pass

class _mutator_groups(SpanProperty):

    def __init__(self, spans: 'Spans') -> None:
        super().__init__(spans)
        self.groups: dict[int, set[tuple[int, int]]] = defaultdict(set)

    def start_span(self, i: int, label_index: int) -> None:
        pass

    def finish(self) -> Iterable[set[tuple[int, int]]]:
        pass

class Spans:
    """A lazy collection of ``Span`` objects, derived from
    the record of recorded behaviour in ``SpanRecord``.

    Behaves logically as if it were a list of ``Span`` objects,
    but actually mostly exists as a compact store of information
    for them to reference into. All properties on here are best
    understood as the backing storage for ``Span`` and are
    described there.
    """

    def __init__(self, record: SpanRecord) -> None:
        self.trail = record.trail
        self.labels = record.labels
        self.__length = self.trail.count(TrailType.STOP_SPAN_DISCARD) + record.trail.count(TrailType.STOP_SPAN_NO_DISCARD)
        self.__children: list[Sequence[int]] | None = None

    @cached_property
    def starts_and_ends(self) -> tuple[IntList, IntList]:
        pass

    @property
    def starts(self) -> IntList:
        pass

    @property
    def ends(self) -> IntList:
        pass

    @cached_property
    def discarded(self) -> frozenset[int]:
        pass

    @cached_property
    def parentage(self) -> IntList:
        pass

    @cached_property
    def depths(self) -> IntList:
        pass

    @cached_property
    def label_indices(self) -> IntList:
        pass

    @cached_property
    def mutator_groups(self) -> list[set[tuple[int, int]]]:
        pass

    @property
    def children(self) -> list[Sequence[int]]:
        pass

    def __len__(self) -> int:
        return self.__length

    def __getitem__(self, i: int) -> Span:
        n = self.__length
        if i < -n or i >= n:
            raise IndexError(f'Index {i} out of range [-{n}, {n})')
        if i < 0:
            i += n
        return Span(self, i)

    def __iter__(self) -> Iterator[Span]:
        for i in range(len(self)):
            yield self[i]

class _Overrun:
    status: Status = Status.OVERRUN

    def __repr__(self) -> str:
        return 'Overrun'
Overrun = _Overrun()

class DataObserver:
    """Observer class for recording the behaviour of a
    ConjectureData object, primarily used for tracking
    the behaviour in the tree cache."""

    def conclude_test(self, status: Status, interesting_origin: InterestingOrigin | None) -> None:
        """Called when ``conclude_test`` is called on the
        observed ``ConjectureData``, with the same arguments.

        Note that this is called after ``freeze`` has completed.
        """
        pass

    def kill_branch(self) -> None:
        """Mark this part of the tree as not worth re-exploring."""
        pass

    def draw_integer(self, value: int, *, constraints: IntegerConstraints, was_forced: bool) -> None:
        pass

    def draw_float(self, value: float, *, constraints: FloatConstraints, was_forced: bool) -> None:
        pass

    def draw_string(self, value: str, *, constraints: StringConstraints, was_forced: bool) -> None:
        pass

    def draw_bytes(self, value: bytes, *, constraints: BytesConstraints, was_forced: bool) -> None:
        pass

    def draw_boolean(self, value: bool, *, constraints: BooleanConstraints, was_forced: bool) -> None:
        pass

@dataclass(slots=True, frozen=True)
class ConjectureResult:
    """Result class storing the parts of ConjectureData that we
    will care about after the original ConjectureData has outlived its
    usefulness."""
    status: Status
    interesting_origin: InterestingOrigin | None
    nodes: tuple[ChoiceNode, ...] = field(repr=False, compare=False)
    length: int
    output: str
    expected_exception: BaseException | None
    expected_traceback: str | None
    has_discards: bool
    target_observations: TargetObservations
    tags: frozenset[StructuralCoverageTag]
    spans: Spans = field(repr=False, compare=False)
    arg_slices: set[tuple[int, int]] = field(repr=False)
    slice_comments: dict[tuple[int, int], str] = field(repr=False)
    misaligned_at: MisalignedAt | None = field(repr=False)
    cannot_proceed_scope: CannotProceedScopeT | None = field(repr=False)

    def as_result(self) -> 'ConjectureResult':
        pass

    @property
    def choices(self) -> tuple[ChoiceT, ...]:
        pass

class ConjectureData:

    @classmethod
    def for_choices(cls, choices: Sequence[ChoiceTemplate | ChoiceT], *, observer: DataObserver | None=None, provider: PrimitiveProvider | type[PrimitiveProvider]=HypothesisProvider, random: Random | None=None) -> 'ConjectureData':
        pass

    def __init__(self, *, random: Random | None, observer: DataObserver | None=None, provider: PrimitiveProvider | type[PrimitiveProvider]=HypothesisProvider, prefix: Sequence[ChoiceTemplate | ChoiceT] | None=None, max_choices: int | None=None, provider_kw: dict[str, Any] | None=None) -> None:
        from hypothesis.internal.conjecture.engine import BUFFER_SIZE
        if observer is None:
            observer = DataObserver()
        if provider_kw is None:
            provider_kw = {}
        elif not isinstance(provider, type):
            raise InvalidArgument(f'Expected provider={provider!r} to be a class since provider_kw={provider_kw!r} was passed, but got an instance instead.')
        assert isinstance(observer, DataObserver)
        self.observer = observer
        self.max_choices = max_choices
        self.max_length = BUFFER_SIZE
        self.overdraw = 0
        self._random = random
        self.length: int = 0
        self.index: int = 0
        self.output: str = ''
        self.status: Status = Status.VALID
        self.frozen: bool = False
        self.testcounter: int = threadlocal.global_test_counter
        threadlocal.global_test_counter += 1
        self.start_time = time.perf_counter()
        self.gc_start_time = gc_cumulative_time()
        self.events: dict[str, str | int | float] = {}
        self.interesting_origin: InterestingOrigin | None = None
        self.draw_times: dict[str, float] = {}
        self._stateful_run_times: dict[str, float] = defaultdict(float)
        self.max_depth: int = 0
        self.has_discards: bool = False
        self.provider: PrimitiveProvider = provider(self, **provider_kw) if isinstance(provider, type) else provider
        assert isinstance(self.provider, PrimitiveProvider)
        self.__result: ConjectureResult | None = None
        self.target_observations: TargetObservations = {}
        self.tags: set[StructuralCoverageTag] = set()
        self.labels_for_structure_stack: list[set[int]] = []
        self.__spans: Spans | None = None
        self.depth: int = -1
        self.__span_record = SpanRecord()
        self.arg_slices: set[tuple[int, int]] = set()
        self.slice_comments: dict[tuple[int, int], str] = {}
        self._observability_args: dict[str, Any] = {}
        self._observability_predicates: defaultdict[str, PredicateCounts] = defaultdict(PredicateCounts)
        self._sampled_from_all_strategies_elements_message: tuple[str, object] | None = None
        self._shared_strategy_draws: dict[Hashable, tuple[Any, SearchStrategy]] = {}
        self._shared_data_strategy: DataObject | None = None
        self._stateful_repr_parts: list[Any] | None = None
        self.states_for_ids: dict[int, RandomState] | None = None
        self.seeds_to_states: dict[Any, RandomState] | None = None
        self.hypothesis_runner: Any = not_set
        self.expected_exception: BaseException | None = None
        self.expected_traceback: str | None = None
        self.prefix = prefix
        self.nodes: tuple[ChoiceNode, ...] = ()
        self.misaligned_at: MisalignedAt | None = None
        self.cannot_proceed_scope: CannotProceedScopeT | None = None
        self.start_span(TOP_LABEL)

    def __repr__(self) -> str:
        return 'ConjectureData(%s, %d choices%s)' % (self.status.name, len(self.nodes), ', frozen' if self.frozen else '')

    @property
    def choices(self) -> tuple[ChoiceT, ...]:
        pass

    @overload
    def _draw(self, choice_type: Literal['integer'], constraints: IntegerConstraints, *, observe: bool, forced: int | None) -> int:
        pass

    @overload
    def _draw(self, choice_type: Literal['float'], constraints: FloatConstraints, *, observe: bool, forced: float | None) -> float:
        pass

    @overload
    def _draw(self, choice_type: Literal['string'], constraints: StringConstraints, *, observe: bool, forced: str | None) -> str:
        pass

    @overload
    def _draw(self, choice_type: Literal['bytes'], constraints: BytesConstraints, *, observe: bool, forced: bytes | None) -> bytes:
        pass

    @overload
    def _draw(self, choice_type: Literal['boolean'], constraints: BooleanConstraints, *, observe: bool, forced: bool | None) -> bool:
        pass

    def _draw(self, choice_type: ChoiceTypeT, constraints: ChoiceConstraintsT, *, observe: bool, forced: ChoiceT | None) -> ChoiceT:
        pass

    def draw_integer(self, min_value: int | None=None, max_value: int | None=None, *, weights: dict[int, float] | None=None, shrink_towards: int=0, forced: int | None=None, observe: bool=True) -> int:
        pass

    def draw_float(self, min_value: float=-math.inf, max_value: float=math.inf, *, allow_nan: bool=True, smallest_nonzero_magnitude: float=SMALLEST_SUBNORMAL, forced: float | None=None, observe: bool=True) -> float:
        pass

    def draw_string(self, intervals: IntervalSet, *, min_size: int=0, max_size: int=COLLECTION_DEFAULT_MAX_SIZE, forced: str | None=None, observe: bool=True) -> str:
        pass

    def draw_bytes(self, min_size: int=0, max_size: int=COLLECTION_DEFAULT_MAX_SIZE, *, forced: bytes | None=None, observe: bool=True) -> bytes:
        pass

    def draw_boolean(self, p: float=0.5, *, forced: bool | None=None, observe: bool=True) -> bool:
        pass

    @overload
    def _pooled_constraints(self, choice_type: Literal['integer'], constraints: IntegerConstraints) -> IntegerConstraints:
        pass

    @overload
    def _pooled_constraints(self, choice_type: Literal['float'], constraints: FloatConstraints) -> FloatConstraints:
        pass

    @overload
    def _pooled_constraints(self, choice_type: Literal['string'], constraints: StringConstraints) -> StringConstraints:
        pass

    @overload
    def _pooled_constraints(self, choice_type: Literal['bytes'], constraints: BytesConstraints) -> BytesConstraints:
        pass

    @overload
    def _pooled_constraints(self, choice_type: Literal['boolean'], constraints: BooleanConstraints) -> BooleanConstraints:
        pass

    def _pooled_constraints(self, choice_type: ChoiceTypeT, constraints: ChoiceConstraintsT) -> ChoiceConstraintsT:
        """Memoize common dictionary objects to reduce memory pressure."""
        pass

    def _pop_choice(self, choice_type: ChoiceTypeT, constraints: ChoiceConstraintsT, *, forced: ChoiceT | None) -> ChoiceT:
        pass

    def as_result(self) -> ConjectureResult | _Overrun:
        """Convert the result of running this test into
        either an Overrun object or a ConjectureResult."""
        pass

    def __assert_not_frozen(self, name: str) -> None:
        pass

    def note(self, value: Any) -> None:
        pass

    def draw(self, strategy: 'SearchStrategy[Ex]', label: int | None=None, observe_as: str | None=None) -> 'Ex':
        pass

    def start_span(self, label: int) -> None:
        pass

    def stop_span(self, *, discard: bool=False) -> None:
        pass

    @property
    def spans(self) -> Spans:
        pass

    def freeze(self) -> None:
        pass

    def choice(self, values: Sequence[T], *, forced: T | None=None, observe: bool=True) -> T:
        pass

    def conclude_test(self, status: Status, interesting_origin: InterestingOrigin | None=None) -> NoReturn:
        pass

    def mark_interesting(self, interesting_origin: InterestingOrigin) -> NoReturn:
        pass

    def mark_invalid(self, why: str | None=None) -> NoReturn:
        pass

    def mark_overrun(self) -> NoReturn:
        pass

def draw_choice(choice_type: ChoiceTypeT, constraints: ChoiceConstraintsT, *, random: Random) -> ChoiceT:
    pass