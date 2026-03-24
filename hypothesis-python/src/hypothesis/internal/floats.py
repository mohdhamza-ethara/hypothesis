import math
import struct
from collections.abc import Callable
from sys import float_info
from typing import Literal, SupportsFloat, TypeAlias
SignedIntFormat: TypeAlias = Literal['!h', '!i', '!q']
UnsignedIntFormat: TypeAlias = Literal['!H', '!I', '!Q']
IntFormat: TypeAlias = SignedIntFormat | UnsignedIntFormat
FloatFormat: TypeAlias = Literal['!e', '!f', '!d']
Width: TypeAlias = Literal[16, 32, 64]
STRUCT_FORMATS: dict[int, tuple[UnsignedIntFormat, FloatFormat]] = {16: ('!H', '!e'), 32: ('!I', '!f'), 64: ('!Q', '!d')}
TO_SIGNED_FORMAT: dict[UnsignedIntFormat, SignedIntFormat] = {'!H': '!h', '!I': '!i', '!Q': '!q'}

def reinterpret_bits(x: float | int, from_: str, to: str) -> float | int:
    pass

def float_of(x: SupportsFloat, width: Width) -> float:
    pass

def is_negative(x: SupportsFloat) -> bool:
    pass

def count_between_floats(x: float, y: float, width: int=64) -> int:
    pass

def float_to_int(value: float, width: int=64) -> int:
    pass

def int_to_float(value: int, width: int=64) -> float:
    pass

def next_up(value: float, width: int=64) -> float:
    """Return the first float larger than finite `val` - IEEE 754's `nextUp`.

    From https://stackoverflow.com/a/10426033, with thanks to Mark Dickinson.
    """
    pass

def next_down(value: float, width: int=64) -> float:
    pass

def next_down_normal(value: float, width: int, *, allow_subnormal: bool) -> float:
    pass

def next_up_normal(value: float, width: int, *, allow_subnormal: bool) -> float:
    pass
width_smallest_normals: dict[int, float] = {16: 2 ** (-(2 ** (5 - 1) - 2)), 32: 2 ** (-(2 ** (8 - 1) - 2)), 64: 2 ** (-(2 ** (11 - 1) - 2))}
assert width_smallest_normals[64] == float_info.min
mantissa_mask = (1 << 52) - 1

def make_float_clamper(min_value: float, max_value: float, *, allow_nan: bool, smallest_nonzero_magnitude: float) -> Callable[[float], float]:
    """
    Return a function that clamps positive floats into the given bounds.
    """
    pass

def sign_aware_lte(x: float | int, y: float | int) -> bool:
    """Less-than-or-equals, but strictly orders -0.0 and 0.0"""
    pass

def clamp(lower: float | int, value: float | int, upper: float | int) -> float | int:
    """Given a value and lower/upper bounds, 'clamp' the value so that
    it satisfies lower <= value <= upper.  NaN is mapped to lower."""
    pass
SMALLEST_SUBNORMAL = next_up(0.0)
SIGNALING_NAN = int_to_float(9221120237041090561)
MAX_PRECISE_INTEGER = 2 ** 53
assert math.isnan(SIGNALING_NAN)
assert math.copysign(1, SIGNALING_NAN) == 1