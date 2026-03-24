import math
from collections import Counter
from collections.abc import Iterable
from typing import TYPE_CHECKING, cast
from hypothesis._settings import Phase
from hypothesis.utils.dynamicvariables import DynamicVariable
if TYPE_CHECKING:
    from hypothesis.internal.conjecture.engine import PhaseStatistics, StatisticsDict
collector = DynamicVariable(None)

def note_statistics(stats_dict: 'StatisticsDict') -> None:
    pass

def describe_targets(best_targets: dict[str, float]) -> list[str]:
    """Return a list of lines describing the results of `target`, if any."""
    pass

def format_ms(times: Iterable[float]) -> str:
    """Format `times` into a string representing approximate milliseconds.

    `times` is a collection of durations in seconds.
    """
    pass

def describe_statistics(stats_dict: 'StatisticsDict') -> str:
    """Return a multi-line string describing the passed run statistics.

    `stats_dict` must be a dictionary of data in the format collected by
    `hypothesis.internal.conjecture.engine.ConjectureRunner.statistics`.

    We DO NOT promise that this format will be stable or supported over
    time, but do aim to make it reasonably useful for downstream users.
    It's also meant to support benchmarking for research purposes.

    This function is responsible for the report which is printed in the
    terminal for our pytest --hypothesis-show-statistics option.
    """
    pass