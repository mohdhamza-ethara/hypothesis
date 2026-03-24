import codecs
import copy
import dataclasses
import inspect
import itertools
import platform
import sys
import sysconfig
import typing
from functools import partial
from typing import TYPE_CHECKING, Any, ForwardRef, Optional, TypedDict as TypedDict, get_args
if sys.version_info >= (3, 11):
    BaseExceptionGroup = BaseExceptionGroup
    ExceptionGroup = ExceptionGroup
else:
    from exceptiongroup import BaseExceptionGroup as BaseExceptionGroup, ExceptionGroup as ExceptionGroup
if TYPE_CHECKING:
    from typing_extensions import NotRequired as NotRequired, TypedDict as TypedDict, override as override
    from hypothesis.internal.conjecture.engine import ConjectureRunner
else:
    if sys.version_info[:2] >= (3, 11):
        from typing import NotRequired as NotRequired, TypedDict as TypedDict
    else:
        try:
            from typing_extensions import NotRequired as NotRequired, TypedDict as TypedDict
        except ImportError:

            class NotRequired:
                """A runtime placeholder for the NotRequired type, which is not available in Python <3.11."""

                def __class_getitem__(cls, item):
                    return cls
    try:
        from typing import override as override
    except ImportError:
        try:
            from typing_extensions import override as override
        except ImportError:
            override = lambda f: f
PYPY = platform.python_implementation() == 'PyPy'
GRAALPY = platform.python_implementation() == 'GraalVM'
WINDOWS = platform.system() == 'Windows'
FREE_THREADED_CPYTHON = bool(sysconfig.get_config_var('Py_GIL_DISABLED'))

def add_note(exc, note):
    pass

def escape_unicode_characters(s: str) -> str:
    pass

def int_from_bytes(data: bytes | bytearray) -> int:
    pass

def int_to_bytes(i: int, size: int) -> bytes:
    pass

def int_to_byte(i: int) -> bytes:
    pass

def is_typed_named_tuple(cls: type) -> bool:
    """Return True if cls is probably a subtype of `typing.NamedTuple`.

    Unfortunately types created with `class T(NamedTuple):` actually
    subclass `tuple` directly rather than NamedTuple.  This is annoying,
    and means we just have to hope that nobody defines a different tuple
    subclass with similar attributes.
    """
    pass

def _hint_and_args(x):
    pass

def get_type_hints(thing: object) -> dict[str, Any]:
    """Like the typing version, but tries harder and never errors.

    Tries harder: if the thing to inspect is a class but typing.get_type_hints
    raises an error or returns no hints, then this function will try calling it
    on the __init__ method. This second step often helps with user-defined
    classes on older versions of Python. The third step we take is trying
    to fetch types from the __signature__ property.
    They override any other ones we found earlier.

    Never errors: instead of raising TypeError for uninspectable objects, or
    NameError for unresolvable forward references, just return an empty dict.
    """
    pass

def floor(x):
    pass

def ceil(x):
    pass

def extract_bits(x: int, /, width: int | None=None) -> list[int]:
    pass
try:
    bit_count = int.bit_count
except AttributeError:
    bit_count = lambda self: sum(extract_bits(abs(self)))

def bad_django_TestCase(runner: Optional['ConjectureRunner']) -> bool:
    pass
if sys.version_info[:2] < (3, 12):

    def _asdict_inner(obj, dict_factory):
        pass

    def dataclass_asdict(obj, *, dict_factory=dict):
        """
        A vendored variant of dataclasses.asdict. Includes the bugfix for
        defaultdicts (cpython/32056) for all versions. See also issues/3812.

        This should be removed whenever we drop support for 3.11. We can use the
        standard dataclasses.asdict after that point.
        """
        pass
else:
    dataclass_asdict = dataclasses.asdict
if sys.version_info[:2] < (3, 13):

    def batched(iterable, n, *, strict=False):
        pass
else:
    batched = itertools.batched