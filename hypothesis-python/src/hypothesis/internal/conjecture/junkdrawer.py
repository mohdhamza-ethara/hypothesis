"""A module for miscellaneous useful bits and bobs that don't
obviously belong anywhere else. If you spot a better home for
anything that lives here, please move it."""
import array
import gc
import itertools
import sys
import time
import warnings
from array import ArrayType
from collections.abc import Callable, Iterable, Iterator, Sequence
from threading import Lock
from typing import Any, ClassVar, Generic, Literal, TypeVar, Union, overload
from sortedcontainers import SortedList
from hypothesis.errors import HypothesisWarning
T = TypeVar('T')

def replace_all(ls: Sequence[T], replacements: Iterable[tuple[int, int, Sequence[T]]]) -> list[T]:
    """Substitute multiple replacement values into a list.

    Replacements is a list of (start, end, value) triples.
    """
    pass

class IntList(Sequence[int]):
    """Class for storing a list of non-negative integers compactly.

    We store them as the smallest size integer array we can get
    away with. When we try to add an integer that is too large,
    we upgrade the array to the smallest word size needed to store
    the new value."""
    ARRAY_CODES: ClassVar[list[str]] = ['B', 'H', 'I', 'L', 'Q', 'O']
    NEXT_ARRAY_CODE: ClassVar[dict[str, str]] = dict(itertools.pairwise(ARRAY_CODES))
    __slots__ = ('__underlying',)

    def __init__(self, values: Sequence[int]=()):
        for code in self.ARRAY_CODES:
            try:
                underlying = self._array_or_list(code, values)
                break
            except OverflowError:
                pass
        else:
            raise AssertionError(f'Could not create storage for {values!r}')
        if isinstance(underlying, list):
            for v in underlying:
                if not isinstance(v, int) or v < 0:
                    raise ValueError(f'Could not create IntList for {values!r}')
        self.__underlying: list[int] | ArrayType[int] = underlying

    @classmethod
    def of_length(cls, n: int) -> 'IntList':
        pass

    @staticmethod
    def _array_or_list(code: str, contents: Iterable[int]) -> Union[list[int], 'ArrayType[int]']:
        pass

    def count(self, value: int) -> int:
        pass

    def __repr__(self) -> str:
        return f'IntList({list(self.__underlying)!r})'

    def __len__(self) -> int:
        return len(self.__underlying)

    @overload
    def __getitem__(self, i: int) -> int:
        ...

    @overload
    def __getitem__(self, i: slice) -> 'list[int] | ArrayType[int]':
        ...

    def __getitem__(self, i: int | slice) -> 'int | list[int] | ArrayType[int]':
        return self.__underlying[i]

    def __delitem__(self, i: int | slice) -> None:
        del self.__underlying[i]

    def insert(self, i: int, v: int) -> None:
        pass

    def __iter__(self) -> Iterator[int]:
        return iter(self.__underlying)

    def __eq__(self, other: object) -> bool:
        if self is other:
            return True
        if not isinstance(other, IntList):
            return NotImplemented
        return self.__underlying == other.__underlying

    def __ne__(self, other: object) -> bool:
        if self is other:
            return False
        if not isinstance(other, IntList):
            return NotImplemented
        return self.__underlying != other.__underlying

    def append(self, n: int) -> None:
        pass

    def __setitem__(self, i: int, n: int) -> None:
        while True:
            try:
                self.__underlying[i] = n
                return
            except OverflowError:
                assert n > 0
                self.__upgrade()

    def extend(self, ls: Iterable[int]) -> None:
        pass

    def __upgrade(self) -> None:
        pass

def binary_search(lo: int, hi: int, f: Callable[[int], bool]) -> int:
    """Binary searches in [lo , hi) to find
    n such that f(n) == f(lo) but f(n + 1) != f(lo).
    It is implicitly assumed and will not be checked
    that f(hi) != f(lo).
    """
    pass

class LazySequenceCopy(Generic[T]):
    """A "copy" of a sequence that works by inserting a mask in front
    of the underlying sequence, so that you can mutate it without changing
    the underlying sequence. Effectively behaves as if you could do list(x)
    in O(1) time. The full list API is not supported yet but there's no reason
    in principle it couldn't be."""

    def __init__(self, values: Sequence[T]):
        self.__values = values
        self.__len = len(values)
        self.__mask: dict[int, T] | None = None
        self.__popped_indices: SortedList[int] | None = None

    def __len__(self) -> int:
        if self.__popped_indices is None:
            return self.__len
        return self.__len - len(self.__popped_indices)

    def pop(self, i: int=-1) -> T:
        pass

    def swap(self, i: int, j: int) -> None:
        """Swap the elements ls[i], ls[j]."""
        pass

    def __getitem__(self, i: int) -> T:
        i = self.__underlying_index(i)
        default = self.__values[i]
        if self.__mask is None:
            return default
        else:
            return self.__mask.get(i, default)

    def __setitem__(self, i: int, v: T) -> None:
        i = self.__underlying_index(i)
        if self.__mask is None:
            self.__mask = {}
        self.__mask[i] = v

    def __underlying_index(self, i: int) -> int:
        pass

    def __iter__(self) -> Iterable[T]:
        for i in range(len(self)):
            yield self[i]

def stack_depth_of_caller() -> int:
    """Get stack size for caller's frame.

    From https://stackoverflow.com/a/47956089/9297601 , this is a simple
    but much faster alternative to `len(inspect.stack(0))`.  We use it
    with get/set recursionlimit to make stack overflows non-flaky; see
    https://github.com/HypothesisWorks/hypothesis/issues/2494 for details.
    """
    pass

class StackframeLimiter:

    def __init__(self):
        self._active_contexts = 0
        self._known_limits: set[int] = set()
        self._original_limit: int | None = None

    def _setrecursionlimit(self, new_limit: int, *, check: bool=True) -> None:
        pass

    def enter_context(self, new_limit: int, *, current_limit: int) -> None:
        pass

    def exit_context(self, new_limit: int, *, check: bool=True) -> None:
        pass
_stackframe_limiter = StackframeLimiter()
_stackframe_limiter_lock = Lock()

class ensure_free_stackframes:
    """Context manager that ensures there are at least N free stackframes (for
    a reasonable value of N).
    """

    def __enter__(self) -> None:
        cur_depth = stack_depth_of_caller()
        with _stackframe_limiter_lock:
            self.old_limit = sys.getrecursionlimit()
            self.new_limit = cur_depth + 2000
            assert cur_depth <= 1000, 'Hypothesis would usually add %d to the stack depth of %d here, but we are already much deeper than expected.  Aborting now, to avoid extending the stack limit in an infinite loop...' % (self.new_limit - self.old_limit, self.old_limit)
            try:
                _stackframe_limiter.enter_context(self.new_limit, current_limit=self.old_limit)
            except Exception:
                _stackframe_limiter.exit_context(self.old_limit, check=False)
                raise

    def __exit__(self, *args, **kwargs):
        with _stackframe_limiter_lock:
            _stackframe_limiter.exit_context(self.old_limit)

def find_integer(f: Callable[[int], bool]) -> int:
    """Finds a (hopefully large) integer such that f(n) is True and f(n + 1) is
    False.

    f(0) is assumed to be True and will not be checked.
    """
    pass
_gc_initialized = False
_gc_start: float = 0
_gc_cumulative_time: float = 0
_perf_counter = time.perf_counter

def gc_cumulative_time() -> float:
    pass

def startswith(l1: Sequence[T], l2: Sequence[T]) -> bool:
    pass

def endswith(l1: Sequence[T], l2: Sequence[T]) -> bool:
    pass

def bits_to_bytes(n: int) -> int:
    """The number of bytes required to represent an n-bit number.
    Equivalent to (n + 7) // 8, but slightly faster. This really is
    called enough times that that matters."""
    pass