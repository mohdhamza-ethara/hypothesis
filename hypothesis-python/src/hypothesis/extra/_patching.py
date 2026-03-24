"""
Write patches which add @example() decorators for discovered test cases.

Requires `hypothesis[codemods,ghostwriter]` installed, i.e. black and libcst.

This module is used by Hypothesis' builtin pytest plugin for failing examples
discovered during testing, and by HypoFuzz for _covering_ examples discovered
during fuzzing.
"""
import ast
import difflib
import hashlib
import inspect
import re
import sys
import types
from ast import literal_eval
from collections.abc import Sequence
from contextlib import suppress
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
import libcst as cst
from libcst import matchers as m
from libcst.codemod import CodemodContext, VisitorBasedCodemodCommand
from libcst.metadata import ExpressionContext, ExpressionContextProvider
from hypothesis.configuration import storage_directory
from hypothesis.version import __version__
try:
    import black
except ImportError:
    black = None
HEADER = 'From HEAD Mon Sep 17 00:00:00 2001\nFrom: {author}\nDate: {when:%a, %d %b %Y %H:%M:%S}\nSubject: [PATCH] {msg}\n\n---\n'
FAIL_MSG = 'discovered failure'
_space_only_re = re.compile('^ +$', re.MULTILINE)
_leading_space_re = re.compile('(^[ ]*)(?:[^ \n])', re.MULTILINE)

def dedent(text: str) -> tuple[str, str]:
    pass

def indent(text: str, prefix: str) -> str:
    pass

class AddExamplesCodemod(VisitorBasedCodemodCommand):
    DESCRIPTION = 'Add explicit examples to failing tests.'

    def __init__(self, context: CodemodContext, fn_examples: dict[str, list[tuple[cst.Call, str]]], strip_via: tuple[str, ...]=(), decorator: str='example', width: int=88):
        """Add @example() decorator(s) for failing test(s).

        `code` is the source code of the module where the test functions are defined.
        `fn_examples` is a dict of function name to list-of-failing-examples.
        """
        assert fn_examples, 'This codemod does nothing without fn_examples.'
        super().__init__(context)
        self.decorator_func = cst.parse_expression(decorator)
        self.line_length = width
        value_in_strip_via: Any = m.MatchIfTrue(lambda x: literal_eval(x.value) in strip_via)
        self.strip_matching = m.Call(m.Attribute(m.Call(), m.Name('via')), [m.Arg(m.SimpleString() & value_in_strip_via)])
        self.fn_examples = {k: tuple((d for node, via in nodes if (d := self.__call_node_to_example_dec(node, via)))) for k, nodes in fn_examples.items()}

    def __call_node_to_example_dec(self, node: cst.Call, via: str) -> cst.Decorator | None:
        pass

    def leave_FunctionDef(self, _original_node: cst.FunctionDef, updated_node: cst.FunctionDef) -> cst.FunctionDef:
        pass

def get_patch_for(func: Any, examples: Sequence[tuple[str, str]], *, strip_via: tuple[str, ...]=()) -> tuple[str, str, str] | None:
    pass

def _get_patch_for(func: Any, examples: Sequence[tuple[str, str]], *, strip_via: tuple[str, ...]=(), namespace: dict[str, Any]) -> tuple[str, str] | None:
    pass

def make_patch(triples: Sequence[tuple[str, str, str]], *, msg: str='Hypothesis: add explicit examples', when: datetime | None=None, author: str=f'Hypothesis {__version__} <no-reply@hypothesis.works>') -> str:
    """Create a patch for (fname, before, after) triples."""
    pass

def save_patch(patch: str, *, slug: str='') -> Path:
    pass

def gc_patches(slug: str='') -> None:
    pass