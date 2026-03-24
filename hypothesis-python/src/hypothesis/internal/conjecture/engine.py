import importlib
import math
import threading
import time
from collections import defaultdict
from collections.abc import Callable, Generator, Sequence
from contextlib import AbstractContextManager, contextmanager, nullcontext
from dataclasses import dataclass, field
from datetime import timedelta
from enum import Enum
from random import Random
from typing import Literal, NoReturn, cast
from hypothesis import HealthCheck, Phase, Verbosity, settings as Settings
from hypothesis._settings import local_settings
from hypothesis.database import ExampleDatabase, choices_from_bytes, choices_to_bytes
from hypothesis.errors import BackendCannotProceed, FlakyBackendFailure, HypothesisException, InvalidArgument, StopTest
from hypothesis.internal.cache import LRUReusedCache
from hypothesis.internal.compat import NotRequired, TypedDict, ceil, override
from hypothesis.internal.conjecture.choice import ChoiceConstraintsT, ChoiceKeyT, ChoiceNode, ChoiceT, ChoiceTemplate, choices_key
from hypothesis.internal.conjecture.data import ConjectureData, ConjectureResult, DataObserver, Overrun, Status, _Overrun
from hypothesis.internal.conjecture.datatree import DataTree, PreviouslyUnseenBehaviour, TreeRecordingObserver
from hypothesis.internal.conjecture.junkdrawer import ensure_free_stackframes, startswith
from hypothesis.internal.conjecture.pareto import NO_SCORE, ParetoFront, ParetoOptimiser
from hypothesis.internal.conjecture.providers import AVAILABLE_PROVIDERS, HypothesisProvider, PrimitiveProvider
from hypothesis.internal.conjecture.shrinker import Shrinker, ShrinkPredicateT, sort_key
from hypothesis.internal.escalation import InterestingOrigin
from hypothesis.internal.healthcheck import fail_health_check
from hypothesis.internal.observability import Observation, with_observability_callback
from hypothesis.reporting import base_report, report, verbose_report
MAX_SHRINKS: int = 500
MAX_SHRINKING_SECONDS: int = 300
BUFFER_SIZE: int = 8 * 1024
CACHE_SIZE: int = 10000
MIN_TEST_CALLS: int = 10
_random = Random()

def shortlex(s):
    pass

@dataclass(slots=True, frozen=False)
class HealthCheckState:
    valid_examples: int = field(default=0)
    invalid_examples: int = field(default=0)
    overrun_examples: int = field(default=0)
    draw_times: defaultdict[str, list[float]] = field(default_factory=lambda: defaultdict(list))

    @property
    def total_draw_time(self) -> float:
        pass

    def timing_report(self) -> str:
        """Return a terminal report describing what was slow."""
        pass

def _invalid_thresholds(*, r: float, c: float) -> tuple[int, int]:
    pass
INVALID_THRESHOLD_BASE, INVALID_PER_VALID = _invalid_thresholds(r=0.01, c=0.99)

class ExitReason(Enum):
    max_examples = 'settings.max_examples={s.max_examples}'
    max_iterations = 'settings.max_examples={s.max_examples}, but < 1% of examples satisfied assumptions'
    max_shrinks = f'shrunk example {MAX_SHRINKS} times'
    finished = 'nothing left to do'
    flaky = 'test was flaky'
    very_slow_shrinking = 'shrinking was very slow'

    def describe(self, settings: Settings) -> str:
        pass

class RunIsComplete(Exception):
    pass

def _get_provider(backend: str) -> PrimitiveProvider | type[PrimitiveProvider]:
    pass

class CallStats(TypedDict):
    status: str
    runtime: float
    drawtime: float
    gctime: float
    events: list[str]
PhaseStatistics = TypedDict('PhaseStatistics', {'duration-seconds': float, 'test-cases': list[CallStats], 'distinct-failures': int, 'shrinks-successful': int})
StatisticsDict = TypedDict('StatisticsDict', {'generate-phase': NotRequired[PhaseStatistics], 'reuse-phase': NotRequired[PhaseStatistics], 'shrink-phase': NotRequired[PhaseStatistics], 'stopped-because': NotRequired[str], 'targets': NotRequired[dict[str, float]], 'nodeid': NotRequired[str]})

def choice_count(choices: Sequence[ChoiceT | ChoiceTemplate]) -> int | None:
    pass

class DiscardObserver(DataObserver):

    @override
    def kill_branch(self) -> NoReturn:
        pass

def realize_choices(data: ConjectureData, *, for_failure: bool) -> None:
    pass

class ConjectureRunner:

    def __init__(self, test_function: Callable[[ConjectureData], None], *, settings: Settings | None=None, random: Random | None=None, database_key: bytes | None=None, ignore_limits: bool=False, thread_overlap: dict[int, bool] | None=None) -> None:
        self._test_function: Callable[[ConjectureData], None] = test_function
        self.settings: Settings = settings or Settings()
        self.shrinks: int = 0
        self.finish_shrinking_deadline: float | None = None
        self.call_count: int = 0
        self.misaligned_count: int = 0
        self.valid_examples: int = 0
        self.invalid_examples: int = 0
        self.overrun_examples: int = 0
        self.random: Random = random or Random(_random.getrandbits(128))
        self.database_key: bytes | None = database_key
        self.ignore_limits: bool = ignore_limits
        self.thread_overlap = {} if thread_overlap is None else thread_overlap
        self._current_phase: str = '(not a phase)'
        self.statistics: StatisticsDict = {}
        self.stats_per_test_case: list[CallStats] = []
        self.interesting_examples: dict[InterestingOrigin, ConjectureResult] = {}
        self.first_bug_found_at: int | None = None
        self.last_bug_found_at: int | None = None
        self.first_bug_found_time: float = math.inf
        self.shrunk_examples: set[InterestingOrigin] = set()
        self.health_check_state: HealthCheckState | None = None
        self.tree: DataTree = DataTree()
        self.provider: PrimitiveProvider | type[PrimitiveProvider] = _get_provider(self.settings.backend)
        self.best_observed_targets: defaultdict[str, float] = defaultdict(lambda: NO_SCORE)
        self.best_examples_of_observed_targets: dict[str, ConjectureResult] = {}
        self.pareto_front: ParetoFront | None = None
        if self.database_key is not None and self.settings.database is not None:
            self.pareto_front = ParetoFront(self.random)
            self.pareto_front.on_evict(self.on_pareto_evict)
        self.__data_cache = LRUReusedCache[tuple[ChoiceKeyT, ...], ConjectureResult | _Overrun](CACHE_SIZE)
        self.reused_previously_shrunk_test_case: bool = False
        self.__pending_call_explanation: str | None = None
        self._backend_found_failure: bool = False
        self._backend_exceeded_deadline: bool = False
        self._backend_discard_count: int = 0
        self._verified_by_backend: str | None = None
        self._switch_to_hypothesis_provider: bool = False

    @contextmanager
    def _with_switch_to_hypothesis_provider(self, value: bool) -> Generator[None, None, None]:
        pass

    @property
    def using_hypothesis_backend(self) -> bool:
        pass

    def explain_next_call_as(self, explanation: str) -> None:
        pass

    def clear_call_explanation(self) -> None:
        pass

    @contextmanager
    def _log_phase_statistics(self, phase: Literal['reuse', 'generate', 'shrink']) -> Generator[None, None, None]:
        pass

    @property
    def should_optimise(self) -> bool:
        pass

    def __tree_is_exhausted(self) -> bool:
        pass

    def __stoppable_test_function(self, data: ConjectureData) -> None:
        """Run ``self._test_function``, but convert a ``StopTest`` exception
        into a normal return and avoid raising anything flaky for RecursionErrors.
        """
        pass

    def _cache_key(self, choices: Sequence[ChoiceT]) -> tuple[ChoiceKeyT, ...]:
        pass

    def _cache(self, data: ConjectureData) -> None:
        pass

    def cached_test_function(self, choices: Sequence[ChoiceT | ChoiceTemplate], *, error_on_discard: bool=False, extend: int | Literal['full']=0) -> ConjectureResult | _Overrun:
        """
        If ``error_on_discard`` is set to True this will raise ``ContainsDiscard``
        in preference to running the actual test function. This is to allow us
        to skip test cases we expect to be redundant in some cases. Note that
        it may be the case that we don't raise ``ContainsDiscard`` even if the
        result has discards if we cannot determine from previous runs whether
        it will have a discard.
        """
        pass

    def test_function(self, data: ConjectureData) -> None:
        pass

    def on_pareto_evict(self, data: ConjectureResult) -> None:
        pass

    def generate_novel_prefix(self) -> tuple[ChoiceT, ...]:
        """Uses the tree to proactively generate a starting choice sequence
        that we haven't explored yet for this test.

        When this method is called, we assume that there must be at
        least one novel prefix left to find. If there were not, then the
        test run should have already stopped due to tree exhaustion.
        """
        pass

    def record_for_health_check(self, data: ConjectureData) -> None:
        pass

    def save_choices(self, choices: Sequence[ChoiceT], sub_key: bytes | None=None) -> None:
        pass

    def downgrade_choices(self, choices: Sequence[ChoiceT]) -> None:
        pass

    def sub_key(self, sub_key: bytes | None) -> bytes | None:
        pass

    @property
    def secondary_key(self) -> bytes | None:
        pass

    @property
    def pareto_key(self) -> bytes | None:
        pass

    def debug(self, message: str) -> None:
        pass

    @property
    def report_debug_info(self) -> bool:
        pass

    def debug_data(self, data: ConjectureData | ConjectureResult) -> None:
        pass

    def observe_for_provider(self) -> AbstractContextManager:
        pass

    def run(self) -> None:
        pass

    @property
    def database(self) -> ExampleDatabase | None:
        pass

    def has_existing_examples(self) -> bool:
        pass

    def reuse_existing_examples(self) -> None:
        """If appropriate (we have a database and have been told to use it),
        try to reload existing examples from the database.

        If there are a lot we don't try all of them. We always try the
        smallest example in the database (which is guaranteed to be the
        last failure) and the largest (which is usually the seed example
        which the last failure came from but we don't enforce that). We
        then take a random sampling of the remainder and try those. Any
        examples that are no longer interesting are cleared out.
        """
        pass

    def exit_with(self, reason: ExitReason) -> None:
        pass

    def should_generate_more(self) -> bool:
        pass

    def generate_new_examples(self) -> None:
        pass

    def generate_mutations_from(self, data: ConjectureData | ConjectureResult) -> None:
        pass

    def optimise_targets(self) -> None:
        """If any target observations have been made, attempt to optimise them
        all."""
        pass

    def pareto_optimise(self) -> None:
        pass

    def _run(self) -> None:
        pass

    def new_conjecture_data(self, prefix: Sequence[ChoiceT | ChoiceTemplate], *, observer: DataObserver | None=None, max_choices: int | None=None) -> ConjectureData:
        pass

    def shrink_interesting_examples(self) -> None:
        """If we've found interesting examples, try to replace each of them
        with a minimal interesting example with the same interesting_origin.

        We may find one or more examples with a new interesting_origin
        during the shrink process. If so we shrink these too.
        """
        pass

    def clear_secondary_key(self) -> None:
        pass

    def shrink(self, example: ConjectureData | ConjectureResult, predicate: ShrinkPredicateT | None=None, allow_transition: Callable[[ConjectureData | ConjectureResult, ConjectureData], bool] | None=None) -> ConjectureData | ConjectureResult:
        pass

    def new_shrinker(self, example: ConjectureData | ConjectureResult, predicate: ShrinkPredicateT | None=None, allow_transition: Callable[[ConjectureData | ConjectureResult, ConjectureData], bool] | None=None) -> Shrinker:
        pass

    def passing_choice_sequences(self, prefix: Sequence[ChoiceNode]=()) -> frozenset[tuple[ChoiceNode, ...]]:
        """Return a collection of choice sequence nodes which cause the test to pass.
        Optionally restrict this by a certain prefix, which is useful for explain mode.
        """
        pass

class ContainsDiscard(Exception):
    pass