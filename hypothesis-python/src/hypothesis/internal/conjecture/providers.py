import abc
import contextlib
import math
import sys
import warnings
from collections.abc import Iterable
from contextlib import AbstractContextManager, contextmanager
from functools import cached_property
from random import Random
from sys import float_info
from typing import TYPE_CHECKING, Any, ClassVar, Literal, Optional, TypeAlias, TypedDict, TypeVar
from sortedcontainers import SortedSet
from hypothesis.errors import HypothesisWarning
from hypothesis.internal.cache import LRUCache
from hypothesis.internal.compat import WINDOWS, int_from_bytes
from hypothesis.internal.conjecture.choice import ChoiceConstraintsT, ChoiceT, ChoiceTypeT, FloatConstraints, choice_constraints_key, choice_permitted
from hypothesis.internal.conjecture.floats import lex_to_float
from hypothesis.internal.conjecture.junkdrawer import bits_to_bytes
from hypothesis.internal.conjecture.utils import INT_SIZES, INT_SIZES_SAMPLER, Sampler, many
from hypothesis.internal.constants_ast import Constants, constants_from_module, is_local_module_file
from hypothesis.internal.floats import SIGNALING_NAN, float_to_int, make_float_clamper, next_down, next_up
from hypothesis.internal.intervalsets import IntervalSet
from hypothesis.internal.observability import InfoObservationType, TestCaseObservation
if TYPE_CHECKING:
    from hypothesis.internal.conjecture.data import ConjectureData
    from hypothesis.internal.constants_ast import ConstantT
T = TypeVar('T')
LifetimeT: TypeAlias = Literal['test_case', 'test_function']
COLLECTION_DEFAULT_MAX_SIZE = 10 ** 10
AVAILABLE_PROVIDERS: dict[str, str | type['PrimitiveProvider']] = {'hypothesis': 'hypothesis.internal.conjecture.providers.HypothesisProvider', 'hypothesis-urandom': 'hypothesis.internal.conjecture.providers.URandomProvider'}
CacheKeyT: TypeAlias = tuple[ChoiceTypeT, tuple[Any, ...]]
CacheValueT: TypeAlias = tuple[tuple['ConstantT', ...], tuple['ConstantT', ...]]
CONSTANTS_CACHE: LRUCache[CacheKeyT, CacheValueT] = LRUCache(1024)
_constants_integers = [2 ** n for n in range(16, 66)] + [10 ** n for n in range(5, 20)] + [math.factorial(n) for n in range(9, 21)] + [510510, 6469693230, 304250263527210, 32589158477190044730]
_constants_integers.extend([n - 1 for n in _constants_integers] + [n + 1 for n in _constants_integers])
_constants_integers.extend([-x for x in _constants_integers])
assert all((50000 <= abs(n) <= 2 ** 66 for n in _constants_integers))
_constant_floats = [0.5, 1.1, 1.5, 1.9, 1.0 / 3, 10000000.0, 1e-05, 1.175494351e-38, next_up(0.0), float_info.min, float_info.max, 3.402823466e+38, 9007199254740992.0, 1 - 1e-05, 2 + 1e-05, 1.192092896e-07, 2.220446049250313e-16] + [2.0 ** (-n) for n in (24, 14, 149, 126)] + [float_info.min / n for n in (2, 10, 1000, 100000)]
_constant_floats.extend([-x for x in _constant_floats])
assert all((isinstance(f, float) for f in _constant_floats))
_constant_strings = {'undefined', 'null', 'NULL', 'nil', 'NIL', 'true', 'false', 'True', 'False', 'TRUE', 'FALSE', 'None', 'none', 'if', 'then', 'else', '__dict__', '__proto__', '0', '1e100', '0..0', '0/0', '1/0', '+0.0', 'Infinity', '-Infinity', 'Inf', 'INF', 'NaN', '9' * 30, ',./;\'[]\\-=<>?:"{}|_+!@#$%^&*()`~', 'Ω≈ç√∫˜µ≤≥÷åß∂ƒ©˙∆˚¬…æœ∑´®†¥¨ˆøπ“‘¡™£¢∞§¶•ªº–≠¸˛Ç◊ı˜Â¯˘¿ÅÍÎÏ˝ÓÔ\uf8ffÒÚÆ☃Œ„´‰ˇÁ¨ˆØ∏”’`⁄€‹›ﬁﬂ‡°·‚—±', 'Ⱥ', 'Ⱦ', 'æœÆŒﬀʤʨß', '(╯°□°）╯︵ ┻━┻)', '😍', '🇺🇸', '🏻', '👍🏻', 'الكل في المجمو عة', '᚛ᚄᚓᚐᚋᚒᚄ\u1680ᚑᚄᚂᚑᚏᚅ᚜', '𝐓𝐡𝐞 𝐪𝐮𝐢𝐜𝐤 𝐛𝐫𝐨𝐰𝐧 𝐟𝐨𝐱 𝐣𝐮𝐦𝐩𝐬 𝐨𝐯𝐞𝐫 𝐭𝐡𝐞 𝐥𝐚𝐳𝐲 𝐝𝐨𝐠', '𝕿𝖍𝖊 𝖖𝖚𝖎𝖈𝖐 𝖇𝖗𝖔𝖜𝖓 𝖋𝖔𝖝 𝖏𝖚𝖒𝖕𝖘 𝖔𝖛𝖊𝖗 𝖙𝖍𝖊 𝖑𝖆𝖟𝖞 𝖉𝖔𝖌', '𝑻𝒉𝒆 𝒒𝒖𝒊𝒄𝒌 𝒃𝒓𝒐𝒘𝒏 𝒇𝒐𝒙 𝒋𝒖𝒎𝒑𝒔 𝒐𝒗𝒆𝒓 𝒕𝒉𝒆 𝒍𝒂𝒛𝒚 𝒅𝒐𝒈', '𝓣𝓱𝓮 𝓺𝓾𝓲𝓬𝓴 𝓫𝓻𝓸𝔀𝓷 𝓯𝓸𝔁 𝓳𝓾𝓶𝓹𝓼 𝓸𝓿𝓮𝓻 𝓽𝓱𝓮 𝓵𝓪𝔃𝔂 𝓭𝓸𝓰', '𝕋𝕙𝕖 𝕢𝕦𝕚𝕔𝕜 𝕓𝕣𝕠𝕨𝕟 𝕗𝕠𝕩 𝕛𝕦𝕞𝕡𝕤 𝕠𝕧𝕖𝕣 𝕥𝕙𝕖 𝕝𝕒𝕫𝕪 𝕕𝕠𝕘', 'ʇǝɯɐ ʇᴉs ɹolop ɯnsdᴉ ɯǝɹo˥', 'NUL', 'COM1', 'LPT1', 'Scunthorpe', 'Ṱ̺̺̕o͞ ̷i̲̬͇̪͙n̝̗͕v̟̜̘̦͟o̶̙̰̠kè͚̮̺̪̹̱̤ ̖t̝͕̳̣̻̪͞h̼͓̲̦̳̘̲e͇̣̰̦̬͎ ̢̼̻̱̘h͚͎͙̜̣̲ͅi̦̲̣̰̤v̻͍e̺̭̳̪̰-m̢iͅn̖̺̞̲̯̰d̵̼̟͙̩̼̘̳ ̞̥̱̳̭r̛̗̘e͙p͠r̼̞̻̭̗e̺̠̣͟s̘͇̳͍̝͉e͉̥̯̞̲͚̬͜ǹ̬͎͎̟̖͇̤t͍̬̤͓̼̭͘ͅi̪̱n͠g̴͉ ͏͉ͅc̬̟h͡a̫̻̯͘o̫̟̖͍̙̝͉s̗̦̲.̨̹͈̣', 'मनीष منش', 'पन्ह पन्ह त्र र्च कृकृ ड्ड न्हृे إلا بسم الله', 'lorem لا بسم الله ipsum 你好1234你好'}
GLOBAL_CONSTANTS = Constants(integers=SortedSet(_constants_integers), floats=SortedSet(_constant_floats, key=float_to_int), bytes=SortedSet(), strings=SortedSet(_constant_strings))
_local_constants = Constants(integers=SortedSet(), floats=SortedSet(key=float_to_int), bytes=SortedSet(), strings=SortedSet())
_seen_modules: set = set()
_sys_modules_len: int | None = None

def _get_local_constants() -> Constants:
    pass

@contextmanager
def with_register_backend(name, provider_cls):
    pass

class _BackendInfoMsg(TypedDict):
    type: InfoObservationType
    title: str
    content: str | dict[str, Any]

class PrimitiveProvider(abc.ABC):
    """
    |PrimitiveProvider| is the implementation interface of a
    :ref:`Hypothesis backend <alternative-backends>`.

    A |PrimitiveProvider| is required to implement the following five
    ``draw_*`` methods:

    * |PrimitiveProvider.draw_integer|
    * |PrimitiveProvider.draw_boolean|
    * |PrimitiveProvider.draw_float|
    * |PrimitiveProvider.draw_string|
    * |PrimitiveProvider.draw_bytes|

    Each strategy in Hypothesis generates values by drawing a series of choices
    from these five methods. By overriding them, a |PrimitiveProvider| can control
    the distribution of inputs generated by Hypothesis.

    For example, :pypi:`hypothesis-crosshair` implements a |PrimitiveProvider|
    which uses an SMT solver to generate inputs that uncover new branches.

    Once you implement a |PrimitiveProvider|, you can make it available for use
    through |AVAILABLE_PROVIDERS|.
    """
    lifetime: ClassVar[LifetimeT] = 'test_function'
    avoid_realization: ClassVar[bool] = False
    add_observability_callback: ClassVar[bool] = False

    def __init__(self, conjecturedata: Optional['ConjectureData'], /) -> None:
        self._cd = conjecturedata

    @abc.abstractmethod
    def draw_boolean(self, p: float=0.5) -> bool:
        """
        Draw a boolean choice.

        Parameters
        ----------
        p: float
            The probability of returning ``True``. Between 0 and 1 inclusive.

            Except for ``0`` and ``1``, the value of ``p`` is a hint provided by
            Hypothesis, and may be ignored by the backend.

            If ``0``, the provider must return ``False``. If ``1``, the provider
            must return ``True``.
        """
        pass

    @abc.abstractmethod
    def draw_integer(self, min_value: int | None=None, max_value: int | None=None, *, weights: dict[int, float] | None=None, shrink_towards: int=0) -> int:
        """
        Draw an integer choice.

        Parameters
        ----------
        min_value : int | None
            (Inclusive) lower bound on the integer value. If ``None``, there is
            no lower bound.
        max_value : int | None
            (Inclusive) upper bound on the integer value. If ``None``, there is
            no upper bound.
        weights: dict[int, float] | None
            Maps keys in the range [``min_value``, ``max_value``] to the probability
            of returning that key.
        shrink_towards: int
            The integer to shrink towards. This is not used during generation and
            can be ignored by backends.
        """
        pass

    @abc.abstractmethod
    def draw_float(self, *, min_value: float=-math.inf, max_value: float=math.inf, allow_nan: bool=True, smallest_nonzero_magnitude: float) -> float:
        """
        Draw a float choice.

        Parameters
        ----------
        min_value : float
            (Inclusive) lower bound on the float value.
        max_value : float
            (Inclusive) upper bound on the float value.
        allow_nan : bool
            If ``False``, it is invalid to return ``math.nan``.
        smallest_nonzero_magnitude : float
            The smallest allowed nonzero magnitude. ``draw_float`` should not
            return a float ``f`` if ``abs(f) < smallest_nonzero_magnitude``.
        """
        pass

    @abc.abstractmethod
    def draw_string(self, intervals: IntervalSet, *, min_size: int=0, max_size: int=COLLECTION_DEFAULT_MAX_SIZE) -> str:
        """
        Draw a string choice.

        Parameters
        ----------
        intervals : IntervalSet
            The set of codepoints to sample from.
        min_size : int
            (Inclusive) lower bound on the string length.
        max_size : int
            (Inclusive) upper bound on the string length.
        """
        pass

    @abc.abstractmethod
    def draw_bytes(self, min_size: int=0, max_size: int=COLLECTION_DEFAULT_MAX_SIZE) -> bytes:
        """
        Draw a bytes choice.

        Parameters
        ----------
        min_size : int
            (Inclusive) lower bound on the bytes length.
        max_size : int
            (Inclusive) upper bound on the bytes length.
        """
        pass

    def per_test_case_context_manager(self) -> AbstractContextManager:
        """
        Returns a context manager which will be entered each time Hypothesis
        starts generating and executing one test case, and exited when that test
        case finishes generating and executing, including if any exception is
        thrown.

        In the lifecycle of a Hypothesis test, this is called before
        generating strategy values for each test case. This is just before any
        :ref:`custom executor <custom-function-execution>` is called.

        Even if not returning a custom context manager, |PrimitiveProvider|
        subclasses are welcome to override this method to know when Hypothesis
        starts and ends the execution of a single test case.
        """
        pass

    def realize(self, value: T, *, for_failure: bool=False) -> T:
        """
        Called whenever hypothesis requires a concrete (non-symbolic) value from
        a potentially symbolic value. Hypothesis will not check that ``value`` is
        symbolic before calling ``realize``, so you should handle the case where
        ``value`` is non-symbolic.

        The returned value should be non-symbolic.  If you cannot provide a value,
        raise |BackendCannotProceed| with a value of ``"discard_test_case"``.

        If ``for_failure`` is ``True``, the value is associated with a failing example.
        In this case, the backend should spend substantially more effort when
        attempting to realize the value, since it is important to avoid discarding
        failing examples. Backends may still raise |BackendCannotProceed| when
        ``for_failure`` is ``True``, if realization is truly impossible or if
        realization takes significantly longer than expected (say, 5 minutes).
        """
        pass

    def replay_choices(self, choices: tuple[ChoiceT, ...]) -> None:
        """
        Called when Hypothesis has discovered a choice sequence which the provider
        may wish to enqueue to replay under its own instrumentation when we next
        ask to generate a test case, rather than generating one from scratch.

        This is used to e.g. warm-start :pypi:`hypothesis-crosshair` with a corpus
        of high-code-coverage inputs discovered by
        `HypoFuzz <https://hypofuzz.com/>`_.
        """
        pass

    def observe_test_case(self) -> dict[str, Any]:
        """Called at the end of the test case when :ref:`observability
        <observability>` is enabled.

        The return value should be a non-symbolic json-encodable dictionary,
        and will be included in observations as ``observation["metadata"]["backend"]``.
        """
        pass

    def observe_information_messages(self, *, lifetime: LifetimeT) -> Iterable[_BackendInfoMsg]:
        """Called at the end of each test case and again at end of the test function.

        Return an iterable of ``{type: info/alert/error, title: str, content: str | dict}``
        dictionaries to be delivered as individual information messages. Hypothesis
        adds the ``run_start`` timestamp and ``property`` name for you.
        """
        pass

    def on_observation(self, observation: TestCaseObservation) -> None:
        """
        Called at the end of each test case which uses this provider, with the same
        ``observation["type"] == "test_case"`` observation that is passed to
        other callbacks added via |add_observability_callback|. This method is not
        called with ``observation["type"] in {"info", "alert", "error"}``
        observations.

        .. important::

            For |PrimitiveProvider.on_observation| to be called by Hypothesis,
            |PrimitiveProvider.add_observability_callback| must be set to ``True``.

            |PrimitiveProvider.on_observation| is explicitly opt-in, as enabling
            observability might increase runtime or memory usage.

        Calls to this method are guaranteed to alternate with calls to
        |PrimitiveProvider.per_test_case_context_manager|. For example:

        .. code-block:: python

            # test function starts
            per_test_case_context_manager()
            on_observation()
            per_test_case_context_manager()
            on_observation()
            ...
            # test function ends

        Note that |PrimitiveProvider.on_observation| will not be called for test
        cases which did not use this provider during generation, for example
        during |Phase.reuse| or |Phase.shrink|, or because Hypothesis switched
        to the standard Hypothesis backend after this backend raised too many
        |BackendCannotProceed| exceptions.
        """
        pass

    def span_start(self, label: int, /) -> None:
        """Marks the beginning of a semantically meaningful span of choices.

        Spans are a depth-first tree structure. A span is opened by a call to
        |PrimitiveProvider.span_start|, and a call to |PrimitiveProvider.span_end|
        closes the most recently opened span. So the following sequence of calls:

        .. code-block:: python

            span_start(label=1)
            n1 = draw_integer()
            span_start(label=2)
            b1 = draw_boolean()
            n2 = draw_integer()
            span_end()
            f1 = draw_float()
            span_end()

        produces the following two spans of choices:

        .. code-block::

            1: [n1, b1, n2, f1]
            2: [b1, n2]

        Hypothesis uses spans to denote "semantically meaningful" sequences of
        choices. For instance, Hypothesis opens a span for the sequence of choices
        made while drawing from each strategy. Not every span corresponds to a
        strategy; the generation of e.g. each element in |st.lists| is also marked
        with a span, among others.

        ``label`` is an opaque integer, which has no defined semantics.
        The only guarantee made by Hypothesis is that all spans with the same
        "meaning" will share the same ``label``. So all spans from the same
        strategy will share the same label, as will e.g. the spans for |st.lists|
        elements.

        Providers can track calls to |PrimitiveProvider.span_start| and
        |PrimitiveProvider.span_end| to learn something about the semantics of
        the test's choice sequence. For instance, a provider could track the depth
        of the span tree, or the number of unique labels, which says something about
        the complexity of the choices being generated. Or a provider could track
        the span tree across test cases in order to determine what strategies are
        being used in what contexts.

        It is possible for Hypothesis to start and immediately stop a span,
        without calling a ``draw_*`` method in between. These spans contain zero
        choices.

        Hypothesis will always balance the number of calls to
        |PrimitiveProvider.span_start| and |PrimitiveProvider.span_end|. A call
        to |PrimitiveProvider.span_start| will always be followed by a call to
        |PrimitiveProvider.span_end| before the end of the test case.

        |PrimitiveProvider.span_start| is called from ``ConjectureData.start_span()``
        internally.
        """
        pass

    def span_end(self, discard: bool, /) -> None:
        """Marks the end of a semantically meaningful span of choices.

        ``discard`` is ``True`` when the draw was filtered out or otherwise marked
        as unlikely to contribute to the input data as seen by the user's test.
        Note however that side effects can make this determination unsound.

        |PrimitiveProvider.span_end| is called from ``ConjectureData.stop_span()``
        internally.
        """
        pass

class HypothesisProvider(PrimitiveProvider):
    lifetime = 'test_case'

    def __init__(self, conjecturedata: Optional['ConjectureData'], /):
        super().__init__(conjecturedata)
        self._random = None if self._cd is None else self._cd._random

    @cached_property
    def _local_constants(self):
        pass

    def _maybe_draw_constant(self, choice_type: ChoiceTypeT, constraints: ChoiceConstraintsT, *, p: float=0.05) -> Optional['ConstantT']:
        pass

    def draw_boolean(self, p: float=0.5) -> bool:
        pass

    def draw_integer(self, min_value: int | None=None, max_value: int | None=None, *, weights: dict[int, float] | None=None, shrink_towards: int=0) -> int:
        pass

    def draw_float(self, *, min_value: float=-math.inf, max_value: float=math.inf, allow_nan: bool=True, smallest_nonzero_magnitude: float) -> float:
        pass

    def draw_string(self, intervals: IntervalSet, *, min_size: int=0, max_size: int=COLLECTION_DEFAULT_MAX_SIZE) -> str:
        pass

    def draw_bytes(self, min_size: int=0, max_size: int=COLLECTION_DEFAULT_MAX_SIZE) -> bytes:
        pass

    def _draw_float(self) -> float:
        pass

    def _draw_unbounded_integer(self) -> int:
        pass

    def _draw_bounded_integer(self, lower: int, upper: int, *, vary_size: bool=True) -> int:
        pass
BYTE_MASKS = [(1 << n) - 1 for n in range(8)]
BYTE_MASKS[0] = 255

class BytestringProvider(PrimitiveProvider):
    lifetime = 'test_case'

    def __init__(self, conjecturedata: Optional['ConjectureData'], /, *, bytestring: bytes):
        super().__init__(conjecturedata)
        self.bytestring = bytestring
        self.index = 0
        self.drawn = bytearray()

    def _draw_bits(self, n):
        pass

    def draw_boolean(self, p: float=0.5) -> bool:
        pass

    def draw_integer(self, min_value: int | None=None, max_value: int | None=None, *, weights: dict[int, float] | None=None, shrink_towards: int=0) -> int:
        pass

    def draw_float(self, *, min_value: float=-math.inf, max_value: float=math.inf, allow_nan: bool=True, smallest_nonzero_magnitude: float) -> float:
        pass

    def _draw_collection(self, min_size, max_size, *, alphabet_size):
        pass

    def draw_string(self, intervals: IntervalSet, *, min_size: int=0, max_size: int=COLLECTION_DEFAULT_MAX_SIZE) -> str:
        pass

    def draw_bytes(self, min_size: int=0, max_size: int=COLLECTION_DEFAULT_MAX_SIZE) -> bytes:
        pass

class URandom(Random):

    @staticmethod
    def _urandom(size: int) -> bytes:
        pass

    def getrandbits(self, k: int) -> int:
        pass

    def random(self) -> float:
        pass

class URandomProvider(HypothesisProvider):

    def __init__(self, conjecturedata: Optional['ConjectureData'], /):
        super().__init__(conjecturedata)
        if WINDOWS:
            warnings.warn('/dev/urandom is not available on windows. Falling back to standard PRNG generation (equivalent to backend="hypothesis").', HypothesisWarning, stacklevel=1)
        else:
            self._random = URandom()