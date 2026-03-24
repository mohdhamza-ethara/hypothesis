import contextlib
import gc
import random
import sys
import warnings
from collections.abc import Callable, Generator, Hashable
from itertools import count
from random import Random
from typing import TYPE_CHECKING, Any
from weakref import WeakValueDictionary
import hypothesis.core
from hypothesis.errors import HypothesisWarning, InvalidArgument
from hypothesis.internal.compat import FREE_THREADED_CPYTHON, GRAALPY, PYPY
if TYPE_CHECKING:
    from typing import Protocol

    class RandomLike(Protocol):

        def seed(self, *args: Any, **kwargs: Any) -> Any:
            pass

        def getstate(self, *args: Any, **kwargs: Any) -> Any:
            pass

        def setstate(self, *args: Any, **kwargs: Any) -> Any:
            pass
else:
    RandomLike = random.Random
_RKEY = count()
_global_random_rkey = next(_RKEY)
RANDOMS_TO_MANAGE: WeakValueDictionary[int, RandomLike] = WeakValueDictionary({_global_random_rkey: random})

class NumpyRandomWrapper:

    def __init__(self) -> None:
        assert 'numpy' in sys.modules
        import numpy.random
        self.seed = numpy.random.seed
        self.getstate = numpy.random.get_state
        self.setstate = numpy.random.set_state
NP_RANDOM: RandomLike | None = None
if not (PYPY or GRAALPY):

    def _get_platform_base_refcount(r: Any) -> int:
        pass
    _PLATFORM_REF_COUNT = _get_platform_base_refcount(object())
else:
    _PLATFORM_REF_COUNT = -1

def register_random(r: RandomLike) -> None:
    """Register (a weakref to) the given Random-like instance for management by
    Hypothesis.

    You can pass instances of structural subtypes of ``random.Random``
    (i.e., objects with seed, getstate, and setstate methods) to
    ``register_random(r)`` to have their states seeded and restored in the same
    way as the global PRNGs from the ``random`` and ``numpy.random`` modules.

    All global PRNGs, from e.g. simulation or scheduling frameworks, should
    be registered to prevent flaky tests. Hypothesis will ensure that the
    PRNG state is consistent for all test runs, always seeding them to zero and
    restoring the previous state after the test, or, reproducibly varied if you
    choose to use the :func:`~hypothesis.strategies.random_module` strategy.

    ``register_random`` only makes `weakrefs
    <https://docs.python.org/3/library/weakref.html#module-weakref>`_ to ``r``,
    thus ``r`` will only be managed by Hypothesis as long as it has active
    references elsewhere at runtime. The pattern ``register_random(MyRandom())``
    will raise a ``ReferenceError`` to help protect users from this issue.
    This check does not occur for the PyPy interpreter. See the following example for
    an illustration of this issue

    .. code-block:: python


       def my_BROKEN_hook():
           r = MyRandomLike()

           # `r` will be garbage collected after the hook resolved
           # and Hypothesis will 'forget' that it was registered
           register_random(r)  # Hypothesis will emit a warning


       rng = MyRandomLike()


       def my_WORKING_hook():
           register_random(rng)
    """
    pass
_known_random_state_hashes: set[Any] = set()

def get_seeder_and_restorer(seed: Hashable=0) -> tuple[Callable[[], None], Callable[[], None]]:
    """Return a pair of functions which respectively seed all and restore
    the state of all registered PRNGs.

    This is used by the core engine via `deterministic_PRNG`, and by users
    via `register_random`.  We support registration of additional random.Random
    instances (or other objects with seed, getstate, and setstate methods)
    to force determinism on simulation or scheduling frameworks which avoid
    using the global random state.  See e.g. #1709.
    """
    pass

@contextlib.contextmanager
def deterministic_PRNG(seed: int=0) -> Generator[None, None, None]:
    """Context manager that handles random.seed without polluting global state.

    See issue #1266 and PR #1295 for details and motivation - in short,
    leaving the global pseudo-random number generator (PRNG) seeded is a very
    bad idea in principle, and breaks all kinds of independence assumptions
    in practice.
    """
    pass