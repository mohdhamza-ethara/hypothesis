import math
import sys
from hypothesis.internal.conjecture.floats import float_to_lex
from hypothesis.internal.conjecture.shrinking.common import Shrinker
from hypothesis.internal.conjecture.shrinking.integer import Integer
from hypothesis.internal.floats import MAX_PRECISE_INTEGER, float_to_int

class Float(Shrinker):

    def setup(self):
        pass

    def make_canonical(self, f):
        pass

    def check_invariants(self, value):
        pass

    def left_is_better(self, left, right):
        pass

    def short_circuit(self):
        pass

    def run_step(self):
        pass