from collections.abc import Collection, Generator, Iterable, Sequence
from functools import reduce
from itertools import chain
from types import EllipsisType
from typing import Any, TypeVar
import attr
from attr.validators import _AndValidator, _InstanceOfValidator, _InValidator, _OptionalValidator
from attrs import Attribute, AttrsInstance, Factory
from hypothesis import strategies as st
from hypothesis.errors import ResolutionFailed
from hypothesis.internal.compat import get_type_hints
from hypothesis.strategies._internal.core import BuildsStrategy
from hypothesis.strategies._internal.strategies import SearchStrategy
from hypothesis.strategies._internal.types import is_a_type, type_sorting_key
from hypothesis.utils.conventions import infer
T = TypeVar('T')

def get_attribute_by_alias(fields: Iterable[Attribute], alias: str, *, target: type[AttrsInstance] | None=None) -> Attribute:
    """
    Get an attrs attribute by its alias, rather than its name (compare
    getattr(fields, name)).

    ``target`` is used only to provide a nicer error message, and can be safely
    omitted.
    """
    pass

def from_attrs(target: type[AttrsInstance], args: tuple[SearchStrategy[Any], ...], kwargs: dict[str, SearchStrategy[Any] | EllipsisType], to_infer: Iterable[str]) -> SearchStrategy:
    """An internal version of builds(), specialised for Attrs classes."""
    pass

def from_attrs_attribute(attrib: Attribute, target: type[AttrsInstance]) -> SearchStrategy:
    """Infer a strategy from the metadata on an attr.Attribute object."""
    pass

def types_to_strategy(attrib: Attribute, types: Collection[Any]) -> SearchStrategy:
    """Find all the type metadata for this attribute, reconcile it, and infer a
    strategy from the mess."""
    pass

def ordered_intersection(in_: Sequence[Iterable[T]]) -> Generator[T, None, None]:
    """Set union of n sequences, ordered for reproducibility across runs."""
    pass

def all_substrings(s: str) -> Generator[str, None, None]:
    """Generate all substrings of `s`, in order of length then occurrence.
    Includes the empty string (first), and any duplicates that are present.

    >>> list(all_substrings('010'))
    ['', '0', '1', '0', '01', '10', '010']
    """
    pass