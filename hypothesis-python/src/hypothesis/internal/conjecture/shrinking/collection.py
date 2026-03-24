from collections import Counter
from hypothesis.internal.conjecture.shrinking.common import Shrinker
from hypothesis.internal.conjecture.shrinking.ordering import Ordering
from hypothesis.internal.conjecture.utils import identity

class Collection(Shrinker):

    def setup(self, *, ElementShrinker, min_size, to_order=identity, from_order=identity):
        pass

    def make_immutable(self, value):
        pass

    def short_circuit(self):
        pass

    def left_is_better(self, left, right):
        pass

    def run_step(self):
        pass