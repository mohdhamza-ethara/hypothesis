import builtins
import collections
import collections.abc
import datetime
import decimal
import fractions
import functools
import inspect
import io
import ipaddress
import numbers
import operator
import os
import random
import re
import sys
import typing
import uuid
import warnings
import zoneinfo
from collections.abc import Iterator
from functools import partial
from pathlib import PurePath
from types import FunctionType
from typing import TYPE_CHECKING, Any, NewType, get_args, get_origin
from hypothesis import strategies as st
from hypothesis.errors import HypothesisException, HypothesisWarning, InvalidArgument, ResolutionFailed
from hypothesis.internal.compat import PYPY, BaseExceptionGroup, ExceptionGroup
from hypothesis.internal.conjecture.utils import many as conjecture_utils_many
from hypothesis.internal.filtering import max_len, min_len
from hypothesis.internal.reflection import get_pretty_function_description
from hypothesis.strategies._internal.ipaddress import SPECIAL_IPv4_RANGES, SPECIAL_IPv6_RANGES, ip_addresses
from hypothesis.strategies._internal.lazy import unwrap_strategies
from hypothesis.strategies._internal.strategies import OneOfStrategy
if TYPE_CHECKING:
    import annotated_types as at
GenericAlias: typing.Any
UnionType: typing.Any
try:
    from types import GenericAlias, UnionType
except ImportError:
    GenericAlias = ()
    UnionType = ()
try:
    import typing_extensions
except ImportError:
    typing_extensions = None
try:
    from typing import _AnnotatedAlias
except ImportError:
    try:
        from typing_extensions import _AnnotatedAlias
    except ImportError:
        _AnnotatedAlias = ()
ConcatenateTypes: tuple = ()
try:
    ConcatenateTypes += (typing.Concatenate,)
except AttributeError:
    pass
try:
    ConcatenateTypes += (typing_extensions.Concatenate,)
except AttributeError:
    pass
ParamSpecTypes: tuple = ()
try:
    ParamSpecTypes += (typing.ParamSpec,)
except AttributeError:
    pass
try:
    ParamSpecTypes += (typing_extensions.ParamSpec,)
except AttributeError:
    pass
TypeGuardTypes: tuple = ()
try:
    TypeGuardTypes += (typing.TypeGuard,)
except AttributeError:
    pass
try:
    TypeGuardTypes += (typing.TypeIs,)
except AttributeError:
    pass
try:
    TypeGuardTypes += (typing_extensions.TypeGuard, typing_extensions.TypeIs)
except AttributeError:
    pass
RequiredTypes: tuple = ()
try:
    RequiredTypes += (typing.Required,)
except AttributeError:
    pass
try:
    RequiredTypes += (typing_extensions.Required,)
except AttributeError:
    pass
NotRequiredTypes: tuple = ()
try:
    NotRequiredTypes += (typing.NotRequired,)
except AttributeError:
    pass
try:
    NotRequiredTypes += (typing_extensions.NotRequired,)
except AttributeError:
    pass
ReadOnlyTypes: tuple = ()
try:
    ReadOnlyTypes += (typing.ReadOnly,)
except AttributeError:
    pass
try:
    ReadOnlyTypes += (typing_extensions.ReadOnly,)
except AttributeError:
    pass
LiteralStringTypes: tuple = ()
try:
    LiteralStringTypes += (typing.LiteralString,)
except AttributeError:
    pass
try:
    LiteralStringTypes += (typing_extensions.LiteralString,)
except AttributeError:
    pass
try:
    extended_get_origin = typing_extensions.get_origin
except AttributeError:
    extended_get_origin = get_origin
NoDefaults = (getattr(typing, 'NoDefault', object()), getattr(typing_extensions, 'NoDefault', object()))
typing_root_type = (typing._Final, typing._GenericAlias)
NON_RUNTIME_TYPES = (typing.Any, typing.Annotated, *ConcatenateTypes, *ParamSpecTypes, *TypeGuardTypes)
for name in ('ClassVar', 'Final', 'NoReturn', 'Self', 'Required', 'NotRequired', 'ReadOnly', 'Never', 'TypeAlias', 'TypeVarTuple', 'Unpack'):
    try:
        NON_RUNTIME_TYPES += (getattr(typing, name),)
    except AttributeError:
        pass
    try:
        NON_RUNTIME_TYPES += (getattr(typing_extensions, name),)
    except AttributeError:
        pass

def type_sorting_key(t):
    """Minimise to None, then non-container types, then container types."""
    pass

def _compatible_args(args, superclass_args):
    """Check that the args of two generic types are compatible for try_issubclass."""
    pass

def try_issubclass(thing, superclass):
    pass

def _evaluate_type_alias_type(thing, *, typevars):
    pass

def evaluate_type_alias_type(thing):
    pass

def is_a_type_alias_type(thing):
    pass

def is_a_union(thing: object) -> bool:
    """Return True if thing is a typing.Union or types.UnionType (in py310)."""
    pass

def is_a_type(thing: object) -> bool:
    """
    Return True if thing is a type or a typing-like thing (union, generic type, etc).
    """
    pass

def is_typing_literal(thing: object) -> bool:
    pass

def is_annotated_type(thing: object) -> bool:
    pass

def get_constraints_filter_map():
    pass

def _get_constraints(args: tuple[Any, ...]) -> Iterator['at.BaseMetadata']:
    pass

def _flat_annotated_repr_parts(annotated_type):
    pass

def find_annotated_strategy(annotated_type):
    pass

def has_type_arguments(type_):
    """Decides whethere or not this type has applied type arguments."""
    pass

def is_generic_type(type_):
    """Decides whether a given type is generic or not."""
    pass
__EVAL_TYPE_TAKES_TYPE_PARAMS = 'type_params' in inspect.signature(typing._eval_type).parameters

def _try_import_forward_ref(thing, typ, *, type_params):
    """
    Tries to import a real bound or default type from ``ForwardRef`` in ``TypeVar``.

    This function is very "magical" to say the least, please don't use it.
    This function fully covered, but is excluded from coverage
    because we can only cover each path in a separate python version.
    """
    pass

def from_typing_type(thing):
    pass

def can_cast(type, value):
    """Determine if value can be cast to type."""
    pass

def _networks(bits):
    pass
utc_offsets = st.builds(datetime.timedelta, minutes=st.integers(0, 59), hours=st.integers(-23, 23))
if sys.version_info < (3, 12):
    _RegistryKeyT: typing.TypeAlias = type
else:
    _RegistryKeyT: typing.TypeAlias = type | typing.TypeAliasType
_global_type_lookup: dict[_RegistryKeyT, st.SearchStrategy | typing.Callable[[type], st.SearchStrategy]] = {type(None): st.none(), bool: st.booleans(), int: st.integers(), float: st.floats(), complex: st.complex_numbers(), fractions.Fraction: st.fractions(), decimal.Decimal: st.decimals(), str: st.text(), bytes: st.binary(), datetime.datetime: st.datetimes(), datetime.date: st.dates(), datetime.time: st.times(), datetime.timedelta: st.timedeltas(), datetime.timezone: st.builds(datetime.timezone, offset=utc_offsets) | st.builds(datetime.timezone, offset=utc_offsets, name=st.text(st.characters())), uuid.UUID: st.uuids(), tuple: st.builds(tuple), list: st.builds(list), set: st.builds(set), collections.abc.MutableSet: st.builds(set), frozenset: st.builds(frozenset), dict: st.builds(dict), FunctionType: st.functions(), type(Ellipsis): st.just(Ellipsis), type(NotImplemented): st.just(NotImplemented), bytearray: st.binary().map(bytearray), numbers.Real: st.floats(), numbers.Rational: st.fractions(), numbers.Number: st.complex_numbers(), numbers.Integral: st.integers(), numbers.Complex: st.complex_numbers(), slice: st.builds(slice, st.none() | st.integers(), st.none() | st.integers(), st.none() | st.integers()), range: st.one_of(st.builds(range, st.integers(min_value=0)), st.builds(range, st.integers(), st.integers()), st.builds(range, st.integers(), st.integers(), st.integers().filter(bool))), ipaddress.IPv4Address: ip_addresses(v=4), ipaddress.IPv6Address: ip_addresses(v=6), ipaddress.IPv4Interface: _networks(32).map(ipaddress.IPv4Interface), ipaddress.IPv6Interface: _networks(128).map(ipaddress.IPv6Interface), ipaddress.IPv4Network: st.one_of(_networks(32).map(lambda x: ipaddress.IPv4Network(x, strict=False)), st.sampled_from(SPECIAL_IPv4_RANGES).map(ipaddress.IPv4Network)), ipaddress.IPv6Network: st.one_of(_networks(128).map(lambda x: ipaddress.IPv6Network(x, strict=False)), st.sampled_from(SPECIAL_IPv6_RANGES).map(ipaddress.IPv6Network)), os.PathLike: st.builds(PurePath, st.text()), UnicodeDecodeError: st.builds(UnicodeDecodeError, st.just('unknown encoding'), st.just(b''), st.just(0), st.just(0), st.just('reason')), UnicodeEncodeError: st.builds(UnicodeEncodeError, st.just('unknown encoding'), st.text(), st.just(0), st.just(0), st.just('reason')), UnicodeTranslateError: st.builds(UnicodeTranslateError, st.text(), st.just(0), st.just(0), st.just('reason')), BaseExceptionGroup: st.builds(BaseExceptionGroup, st.text(), st.lists(st.from_type(BaseException), min_size=1, max_size=5)), ExceptionGroup: st.builds(ExceptionGroup, st.text(), st.lists(st.from_type(Exception), min_size=1, max_size=5)), enumerate: st.builds(enumerate, st.just(())), filter: st.builds(filter, st.just(lambda _: None), st.just(())), map: st.builds(map, st.just(lambda _: None), st.just(())), reversed: st.builds(reversed, st.just(())), zip: st.builds(zip), property: st.builds(property, st.just(lambda _: None)), classmethod: st.builds(classmethod, st.just(lambda self: self)), staticmethod: st.builds(staticmethod, st.just(lambda self: self)), super: st.builds(super, st.from_type(type)), re.Match: st.text().map(lambda c: re.match('.', c, flags=re.DOTALL)).filter(bool), re.Pattern: st.builds(re.compile, st.sampled_from(['', b''])), random.Random: st.randoms(), zoneinfo.ZoneInfo: st.timezones()}
if PYPY:
    _global_type_lookup[builtins.sequenceiterator] = st.builds(iter, st.tuples())
_fallback_type_strategy = st.sampled_from(sorted(_global_type_lookup, key=type_sorting_key))
_global_type_lookup[os._Environ] = st.just(os.environ)
if sys.version_info[:2] < (3, 14):
    _global_type_lookup[typing.ByteString] = st.binary()
    _global_type_lookup[collections.abc.ByteString] = st.binary()
    _global_type_lookup[memoryview] = st.binary().map(memoryview)
_global_type_lookup.update({typing.SupportsAbs: st.one_of(st.booleans(), st.integers(), st.floats(), st.complex_numbers(), st.fractions(), st.decimals(), st.timedeltas()), typing.SupportsRound: st.one_of(st.booleans(), st.integers(), st.floats(), st.decimals(), st.fractions()), typing.SupportsComplex: st.one_of(st.booleans(), st.integers(), st.floats(), st.complex_numbers(), st.decimals(), st.fractions()), typing.SupportsFloat: st.one_of(st.booleans(), st.integers(), st.floats(), st.decimals(), st.fractions(), st.floats().map(str)), typing.SupportsInt: st.one_of(st.booleans(), st.integers(), st.floats(), st.uuids(), st.decimals(), st.from_regex('\\A-?\\d+\\Z').filter(functools.partial(can_cast, int))), typing.SupportsIndex: st.integers() | st.booleans(), typing.SupportsBytes: st.one_of(st.booleans(), st.binary(), st.integers(0, 255), st.lists(st.integers(0, 255)).map(tuple)), typing.BinaryIO: st.builds(io.BytesIO, st.binary()), typing.TextIO: st.builds(io.StringIO, st.text())})

def _from_numpy_type(thing: type) -> st.SearchStrategy | None:
    pass
_global_extra_lookup: dict[str, typing.Callable[[type], st.SearchStrategy | None]] = {'numpy': _from_numpy_type}

def register(type_, fallback=None, *, module=typing):
    pass

@register(type)
@register('Type')
@register('Type', module=typing_extensions)
def resolve_Type(thing):
    pass

@register('List', st.builds(list))
def resolve_List(thing):
    pass

@register('Tuple', st.builds(tuple))
def resolve_Tuple(thing):
    pass

def _can_hash(val):
    pass
ALWAYS_HASHABLE_TYPES = {type(None), bool, int, float, complex, str, bytes}

def _from_hashable_type(type_):
    pass

@register('Set', st.builds(set))
@register(typing.MutableSet, st.builds(set))
def resolve_Set(thing):
    pass

@register('FrozenSet', st.builds(frozenset))
def resolve_FrozenSet(thing):
    pass

@register('Dict', st.builds(dict))
def resolve_Dict(thing):
    pass

@register('DefaultDict', st.builds(collections.defaultdict))
@register('DefaultDict', st.builds(collections.defaultdict), module=typing_extensions)
def resolve_DefaultDict(thing):
    pass

@register(typing.ItemsView, st.builds(dict).map(dict.items))
def resolve_ItemsView(thing):
    pass

@register(typing.KeysView, st.builds(dict).map(dict.keys))
def resolve_KeysView(thing):
    pass

@register(typing.ValuesView, st.builds(dict).map(dict.values))
def resolve_ValuesView(thing):
    pass

@register(typing.Iterator, st.iterables(st.nothing()))
def resolve_Iterator(thing):
    pass

@register(collections.Counter, st.builds(collections.Counter))
def resolve_Counter(thing):
    pass

@register(collections.deque, st.builds(collections.deque))
def resolve_deque(thing):
    pass

@register(collections.ChainMap, st.builds(dict).map(collections.ChainMap))
def resolve_ChainMap(thing):
    pass

@register(collections.OrderedDict, st.builds(dict).map(collections.OrderedDict))
def resolve_OrderedDict(thing):
    pass

@register(typing.Pattern, st.builds(re.compile, st.sampled_from(['', b''])))
def resolve_Pattern(thing):
    pass

@register(typing.Match, st.text().map(partial(re.match, '.', flags=re.DOTALL)).filter(bool))
def resolve_Match(thing):
    pass

class GeneratorStrategy(st.SearchStrategy):

    def __init__(self, yields, returns):
        super().__init__()
        assert isinstance(yields, st.SearchStrategy)
        assert isinstance(returns, st.SearchStrategy)
        self.yields = yields
        self.returns = returns

    def __repr__(self) -> str:
        return f'<generators yields={self.yields!r} returns={self.returns!r}>'

    def do_draw(self, data):
        pass

@register(typing.Generator, GeneratorStrategy(st.none(), st.none()))
def resolve_Generator(thing):
    pass

@register(typing.Callable, st.functions())
def resolve_Callable(thing):
    pass

@register(typing.TypeVar)
@register('TypeVar', module=typing_extensions)
def resolve_TypeVar(thing):
    pass
if sys.version_info[:2] >= (3, 14):

    @register(memoryview, st.binary().map(memoryview))
    def resolve_memoryview(thing):
        pass