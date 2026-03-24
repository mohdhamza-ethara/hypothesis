from collections.abc import Callable
from contextlib import AbstractContextManager
from typing import TypeAlias
from hypothesis._settings import Verbosity, settings
from hypothesis.internal.compat import escape_unicode_characters
from hypothesis.utils.dynamicvariables import DynamicVariable

def default(value: object) -> None:
    pass
ReporterT: TypeAlias = Callable[[object], None]
reporter = DynamicVariable[ReporterT](default)

def current_reporter() -> ReporterT:
    pass

def with_reporter(new_reporter: ReporterT) -> AbstractContextManager[None]:
    pass

def current_verbosity() -> Verbosity:
    pass

def verbose_report(text: str) -> None:
    pass

def debug_report(text: str) -> None:
    pass

def report(text: str) -> None:
    pass

def base_report(text: str) -> None:
    pass