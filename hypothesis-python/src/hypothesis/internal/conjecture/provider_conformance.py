import math
import sys
from collections.abc import Collection, Iterable, Sequence
from typing import Any
from hypothesis import HealthCheck, assume, note, settings as Settings, strategies as st
from hypothesis.errors import BackendCannotProceed
from hypothesis.internal.compat import batched
from hypothesis.internal.conjecture.choice import ChoiceTypeT, choice_permitted
from hypothesis.internal.conjecture.data import ConjectureData
from hypothesis.internal.conjecture.providers import COLLECTION_DEFAULT_MAX_SIZE, HypothesisProvider, PrimitiveProvider, with_register_backend
from hypothesis.internal.floats import SMALLEST_SUBNORMAL, sign_aware_lte
from hypothesis.internal.intervalsets import IntervalSet
from hypothesis.stateful import RuleBasedStateMachine, initialize, precondition, rule
from hypothesis.strategies import DrawFn, SearchStrategy
from hypothesis.strategies._internal.strings import OneCharStringStrategy, TextStrategy

def build_intervals(intervals: list[int]) -> list[tuple[int, int]]:
    pass

def interval_lists(*, min_codepoint: int=0, max_codepoint: int=sys.maxunicode, min_size: int=0) -> SearchStrategy[Iterable[Sequence[int]]]:
    pass

def intervals(*, min_codepoint: int=0, max_codepoint: int=sys.maxunicode, min_size: int=0) -> SearchStrategy[IntervalSet]:
    pass

@st.composite
def integer_weights(draw: DrawFn, min_value: int | None=None, max_value: int | None=None) -> dict[int, float]:
    pass

@st.composite
def integer_constraints(draw, *, use_min_value=None, use_max_value=None, use_shrink_towards=None, use_weights=None, use_forced=False):
    pass

@st.composite
def _collection_constraints(draw: DrawFn, *, forced: Any | None, use_min_size: bool | None=None, use_max_size: bool | None=None) -> dict[str, int]:
    pass

@st.composite
def string_constraints(draw: DrawFn, *, use_min_size: bool | None=None, use_max_size: bool | None=None, use_forced: bool=False) -> Any:
    pass

@st.composite
def bytes_constraints(draw: DrawFn, *, use_min_size: bool | None=None, use_max_size: bool | None=None, use_forced: bool=False) -> Any:
    pass

@st.composite
def float_constraints(draw, *, use_min_value=None, use_max_value=None, use_forced=False):
    pass

@st.composite
def boolean_constraints(draw: DrawFn, *, use_forced: bool=False) -> Any:
    pass

def constraints_strategy(choice_type, strategy_constraints=None, *, use_forced=False):
    pass

def choice_types_constraints(strategy_constraints=None, *, use_forced=False):
    pass

def run_conformance_test(Provider: type[PrimitiveProvider], *, context_manager_exceptions: Collection[type[BaseException]]=(), settings: Settings | None=None, _realize_objects: SearchStrategy[Any]=st.from_type(object) | st.from_type(type).flatmap(st.from_type)) -> None:
    """
    Test that the given ``Provider`` class conforms to the |PrimitiveProvider|
    interface.

    For instance, this tests that ``Provider`` does not return out of bounds
    choices from any of the ``draw_*`` methods, or violate other invariants
    which Hypothesis depends on.

    This function is intended to be called at test-time, not at runtime. It is
    provided by Hypothesis to make it easy for third-party backend authors to
    test their provider. Backend authors wishing to test their provider should
    include a test similar to the following in their test suite:

    .. code-block:: python

        from hypothesis.internal.conjecture.provider_conformance import run_conformance_test

        def test_conformance():
            run_conformance_test(MyProvider)

    If your provider can raise control flow exceptions inside one of the five
    ``draw_*`` methods that are handled by your provider's
    ``per_test_case_context_manager``, pass a list of these exceptions types to
    ``context_manager_exceptions``. Otherwise, ``run_conformance_test`` will
    treat those exceptions as fatal errors.
    """
    pass