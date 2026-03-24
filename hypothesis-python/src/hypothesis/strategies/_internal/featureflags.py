from collections.abc import Hashable, Iterable, Sequence
from typing import Any
from hypothesis.internal.conjecture import utils as cu
from hypothesis.internal.conjecture.data import ConjectureData
from hypothesis.strategies._internal.strategies import SearchStrategy
FEATURE_LABEL = cu.calc_label_from_name('feature flag')

class FeatureFlags:
    """Object that can be used to control a number of feature flags for a
    given test run.

    This enables an approach to data generation called swarm testing (
    see Groce, Alex, et al. "Swarm testing." Proceedings of the 2012
    International Symposium on Software Testing and Analysis. ACM, 2012), in
    which generation is biased by selectively turning some features off for
    each test case generated. When there are many interacting features this can
    find bugs that a pure generation strategy would otherwise have missed.

    FeatureFlags are designed to "shrink open", so that during shrinking they
    become less restrictive. This allows us to potentially shrink to smaller
    test cases that were forbidden during the generation phase because they
    required disabled features.
    """

    def __init__(self, data: ConjectureData | None=None, enabled: Sequence[Any]=(), disabled: Sequence[Any]=(), at_least_one_of: Iterable[Hashable]=()):
        self.__data = data
        self.__is_disabled = {}
        for f in enabled:
            self.__is_disabled[f] = False
        for f in disabled:
            self.__is_disabled[f] = True
        if self.__data is not None:
            self.__p_disabled = self.__data.draw_integer(0, 254) / 255
        else:
            self.__p_disabled = 0.0
        self.__at_least_one_of = set(at_least_one_of)

    def is_enabled(self, name: Any) -> bool:
        """Tests whether the feature named ``name`` should be enabled on this
        test run."""
        pass

    def __repr__(self) -> str:
        enabled = []
        disabled = []
        for name, is_disabled in self.__is_disabled.items():
            if is_disabled:
                disabled.append(name)
            else:
                enabled.append(name)
        return f'FeatureFlags(enabled={enabled!r}, disabled={disabled!r})'

class FeatureStrategy(SearchStrategy[FeatureFlags]):

    def __init__(self, at_least_one_of: Iterable[Hashable]=()):
        super().__init__()
        self._at_least_one_of = frozenset(at_least_one_of)

    def do_draw(self, data: ConjectureData) -> FeatureFlags:
        pass