import threading
from collections.abc import Generator
from contextlib import contextmanager
from typing import Generic, TypeVar
T = TypeVar('T')

class DynamicVariable(Generic[T]):

    def __init__(self, default: T) -> None:
        self.default = default
        self.data = threading.local()

    @property
    def value(self) -> T:
        pass

    @value.setter
    def value(self, value: T) -> None:
        pass

    @contextmanager
    def with_value(self, value: T) -> Generator[None, None, None]:
        pass