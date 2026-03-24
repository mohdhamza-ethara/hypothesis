from hypothesis.internal.conjecture.shrinking.collection import Collection
from hypothesis.internal.conjecture.shrinking.integer import Integer

class String(Collection):

    def __init__(self, initial, predicate, *, intervals, **kwargs):
        super().__init__(list(initial), lambda val: predicate(''.join(val)), to_order=intervals.index_from_char_in_shrink_order, from_order=intervals.char_in_shrink_order, ElementShrinker=Integer, **kwargs)