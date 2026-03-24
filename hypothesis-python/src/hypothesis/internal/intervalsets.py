from collections.abc import Iterable, Sequence
from typing import TYPE_CHECKING, TypeAlias, cast, final
if TYPE_CHECKING:
    from typing_extensions import Self
IntervalsT: TypeAlias = tuple[tuple[int, int], ...]

@final
class IntervalSet:
    """
    A compact and efficient representation of a set of ``(a, b)`` intervals. Can
    be treated like a set of integers, in that ``n in intervals`` will return
    ``True`` if ``n`` is contained in any of the ``(a, b)`` intervals, and
    ``False`` otherwise.
    """

    @classmethod
    def from_string(cls, s: str) -> 'Self':
        """Return a tuple of intervals, covering the codepoints of characters in `s`.

        >>> IntervalSet.from_string('abcdef0123456789')
        ((48, 57), (97, 102))
        """
        pass

    def __init__(self, intervals: Iterable[Sequence[int]]=()) -> None:
        self.intervals: IntervalsT = cast(IntervalsT, tuple((tuple(v) for v in intervals)))
        assert all((len(v) == 2 for v in self.intervals))
        self.offsets: list[int] = [0]
        for u, v in self.intervals:
            self.offsets.append(self.offsets[-1] + v - u + 1)
        self.size = self.offsets.pop()
        self._idx_of_zero = self.index_above(ord('0'))
        self._idx_of_Z = min(self.index_above(ord('Z')), len(self) - 1)

    def __len__(self) -> int:
        return self.size

    def __iter__(self) -> Iterable[int]:
        for u, v in self.intervals:
            yield from range(u, v + 1)

    def __getitem__(self, i: int) -> int:
        if i < 0:
            i = self.size + i
        if i < 0 or i >= self.size:
            raise IndexError(f'Invalid index {i} for [0, {self.size})')
        j = len(self.intervals) - 1
        if self.offsets[j] > i:
            hi = j
            lo = 0
            while lo + 1 < hi:
                mid = (lo + hi) // 2
                if self.offsets[mid] <= i:
                    lo = mid
                else:
                    hi = mid
            j = lo
        t = i - self.offsets[j]
        u, v = self.intervals[j]
        r = u + t
        assert r <= v
        return r

    def __contains__(self, elem: str | int) -> bool:
        if isinstance(elem, str):
            elem = ord(elem)
        assert 0 <= elem <= 1114111
        return any((start <= elem <= end for start, end in self.intervals))

    def __repr__(self) -> str:
        return f'IntervalSet({self.intervals!r})'

    def index(self, value: int) -> int:
        pass

    def index_above(self, value: int) -> int:
        pass

    def __or__(self, other: 'Self') -> 'Self':
        return self.union(other)

    def __sub__(self, other: 'Self') -> 'Self':
        return self.difference(other)

    def __and__(self, other: 'Self') -> 'Self':
        return self.intersection(other)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, IntervalSet) and other.intervals == self.intervals

    def __hash__(self) -> int:
        return hash(self.intervals)

    def union(self, other: 'Self') -> 'Self':
        """Merge two sequences of intervals into a single tuple of intervals.

        Any integer bounded by `x` or `y` is also bounded by the result.

        >>> union([(3, 10)], [(1, 2), (5, 17)])
        ((1, 17),)
        """
        pass

    def difference(self, other: 'Self') -> 'Self':
        """Set difference for lists of intervals. That is, returns a list of
        intervals that bounds all values bounded by x that are not also bounded by
        y. x and y are expected to be in sorted order.

        For example difference([(1, 10)], [(2, 3), (9, 15)]) would
        return [(1, 1), (4, 8)], removing the values 2, 3, 9 and 10 from the
        interval.
        """
        pass

    def intersection(self, other: 'Self') -> 'Self':
        """Set intersection for lists of intervals."""
        pass

    def char_in_shrink_order(self, i: int) -> str:
        pass

    def index_from_char_in_shrink_order(self, c: str) -> int:
        """
        Inverse of char_in_shrink_order.
        """
        pass