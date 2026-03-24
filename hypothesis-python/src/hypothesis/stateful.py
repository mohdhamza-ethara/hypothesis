"""This module provides support for a stateful style of testing, where tests
attempt to find a sequence of operations that cause a breakage rather than just
a single value.

Notably, the set of steps available at any point may depend on the
execution to date.
"""
import collections
import dataclasses
import inspect
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from functools import lru_cache
from io import StringIO
from time import perf_counter
from typing import Any, ClassVar, TypeVar, overload
from unittest import TestCase
from hypothesis import strategies as st
from hypothesis._settings import HealthCheck, Verbosity, settings as Settings
from hypothesis.control import _current_build_context, current_build_context
from hypothesis.core import TestFunc, given
from hypothesis.errors import FlakyStrategyDefinition, InvalidArgument, InvalidDefinition
from hypothesis.internal.compat import add_note, batched
from hypothesis.internal.conjecture.engine import BUFFER_SIZE
from hypothesis.internal.conjecture.junkdrawer import gc_cumulative_time
from hypothesis.internal.conjecture.utils import calc_label_from_name
from hypothesis.internal.healthcheck import fail_health_check
from hypothesis.internal.observability import observability_enabled
from hypothesis.internal.reflection import function_digest, get_pretty_function_description, nicerepr, proxies
from hypothesis.internal.validation import check_type
from hypothesis.reporting import current_verbosity, report
from hypothesis.strategies._internal.featureflags import FeatureStrategy
from hypothesis.strategies._internal.strategies import Ex, OneOfStrategy, SearchStrategy, check_strategy
from hypothesis.utils.deprecation import note_deprecation
from hypothesis.vendor.pretty import RepresentationPrinter
T = TypeVar('T')
STATE_MACHINE_RUN_LABEL = calc_label_from_name('another state machine step')

def _is_singleton(obj: object) -> bool:
    """
    Returns True if two separately created instances of v will have the same id
    (due to interning).
    """
    pass

class _OmittedArgument:
    """Sentinel class to prevent overlapping overloads in type hints. See comments
    above the overloads of @rule."""

class TestCaseProperty:

    def __get__(self, obj, typ=None):
        if obj is not None:
            typ = type(obj)
        return typ._to_test_case()

    def __set__(self, obj, value):
        raise AttributeError('Cannot set TestCase')

    def __delete__(self, obj):
        raise AttributeError('Cannot delete TestCase')

def get_state_machine_test(state_machine_factory, *, settings=None, _min_steps=0, _flaky_state=None):
    pass

def run_state_machine_as_test(state_machine_factory, *, settings=None, _min_steps=0):
    """Run a state machine definition as a test, either silently doing nothing
    or printing a minimal breaking program and raising an exception.

    state_machine_factory is anything which returns an instance of
    RuleBasedStateMachine when called with no arguments - it can be a class or a
    function. settings will be used to control the execution of the test.
    """
    pass

class StateMachineMeta(type):

    def __setattr__(cls, name, value):
        if name == 'settings' and isinstance(value, Settings):
            descr = f'settings({value.show_changed()})'
            raise AttributeError(f'Assigning {cls.__name__}.settings = {descr} does nothing. Assign to {cls.__name__}.TestCase.settings, or use @{descr} as a decorator on the {cls.__name__} class.')
        return super().__setattr__(name, value)

@dataclass(slots=True, frozen=True)
class _SetupState:
    rules: list['Rule']
    invariants: list['Invariant']
    initializers: list['Rule']

class RuleBasedStateMachine(metaclass=StateMachineMeta):
    """A RuleBasedStateMachine gives you a structured way to define state machines.

    The idea is that a state machine carries the system under test and some supporting
    data. This data can be stored in instance variables or
    divided into Bundles. The state machine has a set of rules which may read data
    from bundles (or just from normal strategies), push data onto
    bundles, change the state of the machine, or verify properties.
    At any given point a random applicable rule will be executed.
    """
    _setup_state_per_class: ClassVar[dict[type, _SetupState]] = {}

    def __init__(self) -> None:
        setup_state = self.setup_state()
        if not setup_state.rules:
            raise InvalidDefinition(f'State machine {type(self).__name__} defines no rules')
        if isinstance((s := vars(type(self)).get('settings')), Settings):
            tname = type(self).__name__
            descr = f'settings({s.show_changed()})'
            raise InvalidDefinition(f'Assigning settings = {descr} as a class attribute does nothing. Assign to {tname}.TestCase.settings, or use @{descr} as a decorator on the {tname} class.')
        self.rules = setup_state.rules
        self.invariants = setup_state.invariants
        self._initialize_rules_to_run = setup_state.initializers.copy()
        self.bundles: dict[str, list] = {}
        self.names_counters: collections.Counter = collections.Counter()
        self.names_list: list[str] = []
        self.names_to_values: dict[str, Any] = {}
        self.__stream = StringIO()
        self.__printer = RepresentationPrinter(self.__stream, context=_current_build_context.value)
        self._rules_strategy = RuleStrategy(self)

    def _pretty_print(self, value):
        pass

    def __repr__(self):
        return f'{type(self).__name__}({nicerepr(self.bundles)})'

    def _new_name(self, target):
        pass

    def _last_names(self, n: int) -> list[str]:
        pass

    def bundle(self, name):
        pass

    @classmethod
    def setup_state(cls):
        pass

    def _repr_step(self, rule: 'Rule', data: Any, result: Any) -> str:
        pass

    def _add_results_to_targets(self, targets, results):
        pass

    def check_invariants(self, settings, output, runtimes):
        pass

    def teardown(self):
        """Called after a run has finished executing to clean up any necessary
        state.

        Does nothing by default.
        """
        pass
    TestCase = TestCaseProperty()

    @classmethod
    @lru_cache
    def _to_test_case(cls):
        pass

@dataclass(slots=True, frozen=False)
class Rule:
    targets: Any
    function: Any
    arguments: Any
    preconditions: Any
    bundles: tuple['Bundle', ...] = field(init=False)
    _cached_hash: int | None = field(init=False, default=None)
    _cached_repr: str | None = field(init=False, default=None)
    arguments_strategies: dict[Any, Any] = field(init=False, default_factory=dict)

    def __post_init__(self):
        bundles = []
        for k, v in sorted(self.arguments.items()):
            assert not isinstance(v, BundleReferenceStrategy)
            if isinstance(v, Bundle):
                bundles.append(v)
                consume = isinstance(v, BundleConsumer)
                v = BundleReferenceStrategy(v.name, consume=consume)
            self.arguments_strategies[k] = v
        self.bundles = tuple(bundles)

    def __repr__(self) -> str:
        if self._cached_repr is None:
            bits = [f'{field.name}={get_pretty_function_description(getattr(self, field.name))}' for field in dataclasses.fields(self) if getattr(self, field.name)]
            self._cached_repr = f"{self.__class__.__name__}({', '.join(bits)})"
        return self._cached_repr

    def __hash__(self):
        if self._cached_hash is None:
            self._cached_hash = hash((self.targets, self.function, tuple(self.arguments.items()), self.preconditions, self.bundles))
        return self._cached_hash
self_strategy = st.runner()

class BundleReferenceStrategy(SearchStrategy):

    def __init__(self, name: str, *, consume: bool=False):
        super().__init__()
        self.name = name
        self.consume = consume

    def do_draw(self, data):
        pass

class Bundle(SearchStrategy[Ex]):
    """A collection of values for use in stateful testing.

    Bundles are a kind of strategy where values can be added by rules,
    and (like any strategy) used as inputs to future rules.

    The ``name`` argument they are passed is the they are referred to
    internally by the state machine; no two bundles may have
    the same name. It is idiomatic to use the attribute
    being assigned to as the name of the Bundle::

        class MyStateMachine(RuleBasedStateMachine):
            keys = Bundle("keys")

    Bundles can contain the same value more than once; this becomes
    relevant when using :func:`~hypothesis.stateful.consumes` to remove
    values again.

    If the ``consume`` argument is set to True, then all values that are
    drawn from this bundle will be consumed (as above) when requested.
    """

    def __init__(self, name: str, *, consume: bool=False, draw_references: bool=True) -> None:
        super().__init__()
        self.name = name
        self.__reference_strategy = BundleReferenceStrategy(name, consume=consume)
        self.draw_references = draw_references

    def do_draw(self, data):
        pass

    def __repr__(self):
        consume = self.__reference_strategy.consume
        if consume is False:
            return f'Bundle(name={self.name!r})'
        return f'Bundle(name={self.name!r}, consume={consume!r})'

    def calc_is_empty(self, recur):
        pass

    def is_currently_empty(self, data):
        pass

    def flatmap(self, expand):
        pass

    def __hash__(self):
        return hash(('Bundle', self.name))

class BundleConsumer(Bundle[Ex]):

    def __init__(self, bundle: Bundle[Ex]) -> None:
        super().__init__(bundle.name, consume=True)

def consumes(bundle: Bundle[Ex]) -> SearchStrategy[Ex]:
    """When introducing a rule in a RuleBasedStateMachine, this function can
    be used to mark bundles from which each value used in a step with the
    given rule should be removed. This function returns a strategy object
    that can be manipulated and combined like any other.

    For example, a rule declared with

    ``@rule(value1=b1, value2=consumes(b2), value3=lists(consumes(b3)))``

    will consume a value from Bundle ``b2`` and several values from Bundle
    ``b3`` to populate ``value2`` and ``value3`` each time it is executed.
    """
    pass

@dataclass(slots=True, frozen=True)
class MultipleResults(Iterable[Ex]):
    values: tuple[Ex, ...]

    def __iter__(self):
        return iter(self.values)

def multiple(*args: T) -> MultipleResults[T]:
    """This function can be used to pass multiple results to the target(s) of
    a rule. Just use ``return multiple(result1, result2, ...)`` in your rule.

    It is also possible to use ``return multiple()`` with no arguments in
    order to end a rule without passing any result.
    """
    pass

def _convert_targets(targets, target):
    """Single validator and converter for target arguments."""
    pass
RULE_MARKER = 'hypothesis_stateful_rule'
INITIALIZE_RULE_MARKER = 'hypothesis_stateful_initialize_rule'
PRECONDITIONS_MARKER = 'hypothesis_stateful_preconditions'
INVARIANT_MARKER = 'hypothesis_stateful_invariant'
_RuleType = Callable[..., MultipleResults[Ex] | Ex]
_RuleWrapper = Callable[[_RuleType[Ex]], _RuleType[Ex]]

def _rule_qualname(f: Any) -> str:
    pass

@overload
def rule(*, targets: Sequence[Bundle[Ex]], target: None=..., **kwargs: SearchStrategy) -> _RuleWrapper[Ex]:
    pass

@overload
def rule(*, target: Bundle[Ex], targets: _OmittedArgument=..., **kwargs: SearchStrategy) -> _RuleWrapper[Ex]:
    pass

@overload
def rule(*, target: None=..., targets: _OmittedArgument=..., **kwargs: SearchStrategy) -> Callable[[Callable[..., None]], Callable[..., None]]:
    pass

def rule(*, targets: Sequence[Bundle[Ex]] | _OmittedArgument=(), target: Bundle[Ex] | None=None, **kwargs: SearchStrategy) -> _RuleWrapper[Ex] | Callable[[Callable[..., None]], Callable[..., None]]:
    """Decorator for RuleBasedStateMachine. Any Bundle present in ``target`` or
    ``targets`` will define where the end result of this function should go. If
    both are empty then the end result will be discarded.

    ``target`` must be a Bundle, or if the result should be replicated to multiple
    bundles you can pass a tuple of them as the ``targets`` argument.
    It is invalid to use both arguments for a single rule.  If the result
    should go to exactly one of several bundles, define a separate rule for
    each case.

    kwargs then define the arguments that will be passed to the function
    invocation. If their value is a Bundle, or if it is ``consumes(b)``
    where ``b`` is a Bundle, then values that have previously been produced
    for that bundle will be provided. If ``consumes`` is used, the value
    will also be removed from the bundle.

    Any other kwargs should be strategies and values from them will be
    provided.
    """
    pass

@overload
def initialize(*, targets: Sequence[Bundle[Ex]], target: None=..., **kwargs: SearchStrategy) -> _RuleWrapper[Ex]:
    pass

@overload
def initialize(*, target: Bundle[Ex], targets: _OmittedArgument=..., **kwargs: SearchStrategy) -> _RuleWrapper[Ex]:
    pass

@overload
def initialize(*, target: None=..., targets: _OmittedArgument=..., **kwargs: SearchStrategy) -> Callable[[Callable[..., None]], Callable[..., None]]:
    pass

def initialize(*, targets: Sequence[Bundle[Ex]] | _OmittedArgument=(), target: Bundle[Ex] | None=None, **kwargs: SearchStrategy) -> _RuleWrapper[Ex] | Callable[[Callable[..., None]], Callable[..., None]]:
    """Decorator for RuleBasedStateMachine.

    An initialize decorator behaves like a rule, but all ``@initialize()`` decorated
    methods will be called before any ``@rule()`` decorated methods, in an arbitrary
    order.  Each ``@initialize()`` method will be called exactly once per run, unless
    one raises an exception - after which only the ``.teardown()`` method will be run.
    ``@initialize()`` methods may not have preconditions.
    """
    pass

@dataclass(slots=True, frozen=True)
class VarReference:
    name: str

def precondition(precond: Callable[[Any], bool]) -> Callable[[TestFunc], TestFunc]:
    """Decorator to apply a precondition for rules in a RuleBasedStateMachine.
    Specifies a precondition for a rule to be considered as a valid step in the
    state machine, which is more efficient than using :func:`~hypothesis.assume`
    within the rule.  The ``precond`` function will be called with the instance of
    RuleBasedStateMachine and should return True or False. Usually it will need
    to look at attributes on that instance.

    For example::

        class MyTestMachine(RuleBasedStateMachine):
            state = 1

            @precondition(lambda self: self.state != 0)
            @rule(numerator=integers())
            def divide_with(self, numerator):
                self.state = numerator / self.state

    If multiple preconditions are applied to a single rule, it is only considered
    a valid step when all of them return True.  Preconditions may be applied to
    invariants as well as rules.
    """
    pass

@dataclass(slots=True, frozen=True)
class Invariant:
    function: Any
    preconditions: Any
    check_during_init: bool

    def __repr__(self) -> str:
        parts = [f'function={get_pretty_function_description(self.function)}', f'self.preconditions={self.preconditions!r}', f'self.check_during_init={self.check_during_init!r}']
        return f"Invariant({', '.join(parts)})"

def invariant(*, check_during_init: bool=False) -> Callable[[TestFunc], TestFunc]:
    """Decorator to apply an invariant for rules in a RuleBasedStateMachine.
    The decorated function will be run after every rule and can raise an
    exception to indicate failed invariants.

    For example::

        class MyTestMachine(RuleBasedStateMachine):
            state = 1

            @invariant()
            def is_nonzero(self):
                assert self.state != 0

    By default, invariants are only checked after all
    :func:`@initialize() <hypothesis.stateful.initialize>` rules have been run.
    Pass ``check_during_init=True`` for invariants which can also be checked
    during initialization.
    """
    pass

class RuleStrategy(SearchStrategy):

    def __init__(self, machine: RuleBasedStateMachine) -> None:
        super().__init__()
        self.machine = machine
        self.rules = machine.rules.copy()
        self.enabled_rules_strategy = st.shared(FeatureStrategy(at_least_one_of={r.function.__name__ for r in self.rules}), key=('enabled rules', machine))
        self.rules.sort(key=lambda rule: (sorted(rule.targets), len(rule.arguments), rule.function.__name__))
        self.rules_strategy = st.sampled_from(self.rules)

    def __repr__(self):
        return f'{self.__class__.__name__}(machine={self.machine.__class__.__name__}({{...}}))'

    def do_draw(self, data):
        pass

    def is_valid(self, rule):
        pass