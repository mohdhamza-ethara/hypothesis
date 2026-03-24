import functools
import os
import re
import subprocess
import sys
import sysconfig
import types
from collections import defaultdict
from collections.abc import Iterable
from enum import IntEnum
from functools import lru_cache, reduce
from os import sep
from pathlib import Path
from typing import TYPE_CHECKING, TypeAlias
from hypothesis._settings import Phase, Verbosity
from hypothesis.internal.compat import PYPY
from hypothesis.internal.escalation import is_hypothesis_file
if TYPE_CHECKING:
    from typing_extensions import Self
Location: TypeAlias = tuple[str, int]
Branch: TypeAlias = tuple[Location | None, Location]
Trace: TypeAlias = frozenset[Branch]

@functools.cache
def should_trace_file(fname: str) -> bool:
    pass
MONITORING_TOOL_ID = 3
if hasattr(sys, 'monitoring'):
    MONITORING_EVENTS = {sys.monitoring.events.LINE: 'trace_line'}

class Tracer:
    """A super-simple branch coverage tracer."""
    __slots__ = ('_branches', '_previous_location', '_should_trace', '_tried_and_failed_to_trace')

    def __init__(self, *, should_trace: bool) -> None:
        self._branches: set[Branch] = set()
        self._previous_location: Location | None = None
        self._tried_and_failed_to_trace = False
        self._should_trace = should_trace and self.can_trace()

    @staticmethod
    def can_trace() -> bool:
        pass

    @property
    def branches(self) -> Trace:
        pass

    def trace(self, frame, event, arg):
        pass

    def trace_line(self, code: types.CodeType, line_number: int) -> None:
        pass

    def __enter__(self) -> 'Self':
        self._tried_and_failed_to_trace = False
        if not self._should_trace:
            return self
        if not hasattr(sys, 'monitoring'):
            sys.settrace(self.trace)
            return self
        try:
            sys.monitoring.use_tool_id(MONITORING_TOOL_ID, 'scrutineer')
        except ValueError:
            self._tried_and_failed_to_trace = True
            return self
        for event, callback_name in MONITORING_EVENTS.items():
            sys.monitoring.set_events(MONITORING_TOOL_ID, event)
            callback = getattr(self, callback_name)
            sys.monitoring.register_callback(MONITORING_TOOL_ID, event, callback)
        return self

    def __exit__(self, *args, **kwargs):
        if not self._should_trace:
            return
        if not hasattr(sys, 'monitoring'):
            sys.settrace(None)
            return
        if self._tried_and_failed_to_trace:
            return
        sys.monitoring.free_tool_id(MONITORING_TOOL_ID)
        for event in MONITORING_EVENTS:
            sys.monitoring.register_callback(MONITORING_TOOL_ID, event, None)
UNHELPFUL_LOCATIONS = ('/contextlib.py', '/inspect.py', '/re.py', '/re/__init__.py', '/warnings.py', '/_pytest/**', '/pluggy/_*.py', '/pygments/*', '/difflib.py', '/reprlib.py', '/typing.py', '/conftest.py', '/pprint.py')

def _glob_to_re(locs: Iterable[str]) -> str:
    """Translate a list of glob patterns to a combined regular expression.
    Only the * and ** wildcards are supported, and patterns including special
    characters will only work by chance."""
    pass

def get_explaining_locations(traces):
    pass
STDLIB_DIRS = {Path(sysconfig.get_path('platstdlib')).resolve(), Path(sysconfig.get_path('stdlib')).resolve()}
SITE_PACKAGES_DIRS = {Path(sysconfig.get_path('purelib')).resolve(), Path(sysconfig.get_path('platlib')).resolve()}
EXPLANATION_STUB = ('Explanation:', '    These lines were always and only run by failing examples:')

class ModuleLocation(IntEnum):
    LOCAL = 0
    SITE_PACKAGES = 1
    STDLIB = 2

    @classmethod
    @lru_cache(1024)
    def from_path(cls, path: str) -> 'ModuleLocation':
        pass

def _sort_key(path: str, lineno: int) -> tuple[int, str, int]:
    pass

def make_report(explanations, *, cap_lines_at=5):
    pass

def explanatory_lines(traces, settings):
    pass

@functools.lru_cache
def _get_git_repo_root() -> Path:
    pass

def tractable_coverage_report(trace: Trace) -> dict[str, list[int]]:
    """Report a simple coverage map which is (probably most) of the user's code."""
    pass