import ast
import hashlib
import inspect
import linecache
import sys
import textwrap
from collections.abc import Callable, MutableMapping
from inspect import Parameter
from typing import Any
from weakref import WeakKeyDictionary
from hypothesis.internal import reflection
from hypothesis.internal.cache import LRUCache
LAMBDA_DESCRIPTION_CACHE: MutableMapping[Callable, str] = WeakKeyDictionary()
LAMBDA_DIGEST_DESCRIPTION_CACHE: LRUCache[tuple[Any], str] = LRUCache(max_size=1000)
AST_LAMBDAS_CACHE: LRUCache[tuple[str], list[ast.Lambda]] = LRUCache(max_size=100)

def extract_all_lambdas(tree):
    pass

def extract_all_attributes(tree):
    pass

def _function_key(f, *, bounded_size=False, ignore_name=False):
    """Returns a digest that differentiates functions that have different sources.

    Either a function or a code object may be passed. If code object, default
    arg/kwarg values are not recoverable - this is the best we can do, and is
    sufficient for the use case of comparing nested lambdas.
    """
    pass

class _op:
    NOP = 9
    LOAD_FAST = 85
    LOAD_FAST_LOAD_FAST = 88
    LOAD_FAST_BORROW = 86
    LOAD_FAST_BORROW_LOAD_FAST_BORROW = 87

def _normalize_code(f, l):
    pass
_module_map: dict[int, str] = {}

def _mimic_lambda_from_node(f, node):
    pass

def _lambda_code_matches_node(f, node):
    pass

def _check_unknown_perfectly_aligned_lambda(candidate):
    pass

def _lambda_description(f, leeway=50, *, fail_if_confused_with_perfect_candidate=False):
    pass

def lambda_description(f):
    """
    Returns a syntactically-valid expression describing `f`. This is often, but
    not always, the exact lambda definition string which appears in the source code.
    The difference comes from parsing the lambda ast into `tree` and then returning
    the result of `ast.unparse(tree)`, which may differ in whitespace, double vs
    single quotes, etc.

    Returns a string indicating an unknown body if the parsing gets confused in any way.
    """
    pass