from hypothesis.internal.conjecture.junkdrawer import find_integer
from hypothesis.internal.conjecture.shrinking.common import Shrinker
'\nThis module implements a shrinker for non-negative integers.\n'

class Integer(Shrinker):
    """Attempts to find a smaller integer. Guaranteed things to try ``0``,

    ``1``, ``initial - 1``, ``initial - 2``. Plenty of optimisations beyond
    that but those are the guaranteed ones.
    """

    def short_circuit(self):
        pass

    def check_invariants(self, value):
        pass

    def left_is_better(self, left, right):
        pass

    def run_step(self):
        pass

    def shift_right(self):
        pass

    def mask_high_bits(self):
        pass

    @property
    def size(self) -> int:
        pass

    def shrink_by_multiples(self, k):
        pass