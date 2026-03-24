import contextlib
import os
import sys
import textwrap
import traceback
from collections.abc import Callable
from dataclasses import dataclass
from functools import partial
from inspect import getfile, getsourcefile
from pathlib import Path
from types import ModuleType, TracebackType
import hypothesis
from hypothesis.errors import _Trimmable
from hypothesis.internal.compat import BaseExceptionGroup
from hypothesis.utils.dynamicvariables import DynamicVariable
FILE_CACHE: dict[ModuleType, dict[str, bool]] = {}

def belongs_to(package: ModuleType) -> Callable[[str], bool]:
    pass
is_hypothesis_file = belongs_to(hypothesis)

def get_trimmed_traceback(exception: BaseException | None=None) -> TracebackType | None:
    """Return the current traceback, minus any frames added by Hypothesis."""
    pass

@dataclass(slots=True, frozen=True)
class InterestingOrigin:
    exc_type: type[BaseException]
    filename: str | None
    lineno: int | None
    context: 'InterestingOrigin | tuple[()]'
    group_elems: 'tuple[InterestingOrigin, ...]'

    def __str__(self) -> str:
        ctx = ''
        if self.context:
            ctx = textwrap.indent(f'\ncontext: {self.context}', prefix='    ')
        group = ''
        if self.group_elems:
            chunks = '\n  '.join((str(x) for x in self.group_elems))
            group = textwrap.indent(f'\nchild exceptions:\n  {chunks}', prefix='    ')
        return f'{self.exc_type.__name__} at {self.filename}:{self.lineno}{ctx}{group}'

    @classmethod
    def from_exception(cls, exception: BaseException, /, seen: tuple[BaseException, ...]=()) -> 'InterestingOrigin':
        pass
current_pytest_item = DynamicVariable(None)

def _get_exceptioninfo():
    pass

def format_exception(err, tb):
    pass