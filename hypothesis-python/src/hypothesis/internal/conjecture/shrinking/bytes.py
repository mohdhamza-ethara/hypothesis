from hypothesis.internal.conjecture.shrinking.collection import Collection
from hypothesis.internal.conjecture.shrinking.integer import Integer

class Bytes(Collection):

    def __init__(self, initial, predicate, **kwargs):
        super().__init__(list(initial), lambda val: predicate(bytes(val)), ElementShrinker=Integer, **kwargs)