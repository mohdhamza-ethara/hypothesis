from array import array
from hypothesis.internal.floats import float_to_int, int_to_float
"\nThis module implements support for arbitrary floating point numbers in\nConjecture. It doesn't make any attempt to get a good distribution, only to\nget a format that will shrink well.\n\nIt works by defining an encoding of non-negative floating point numbers\n(including NaN values with a zero sign bit) that has good lexical shrinking\nproperties.\n\nThis encoding is a tagged union of two separate encodings for floating point\nnumbers, with the tag being the first bit of 64 and the remaining 63-bits being\nthe payload.\n\nIf the tag bit is 0, the next 7 bits are ignored, and the remaining 7 bytes are\ninterpreted as a 7 byte integer in big-endian order and then converted to a\nfloat (there is some redundancy here, as 7 * 8 = 56, which is larger than the\nlargest integer that floating point numbers can represent exactly, so multiple\nencodings may map to the same float).\n\nIf the tag bit is 1, we instead use something that is closer to the normal\nrepresentation of floats (and can represent every non-negative float exactly)\nbut has a better ordering:\n\n1. NaNs are ordered after everything else.\n2. Infinity is ordered after every finite number.\n3. The sign is ignored unless two floating point numbers are identical in\n   absolute magnitude. In that case, the positive is ordered before the\n   negative.\n4. Positive floating point numbers are ordered first by int(x) where\n   encoding(x) < encoding(y) if int(x) < int(y).\n5. If int(x) == int(y) then x and y are sorted towards lower denominators of\n   their fractional parts.\n\nThe format of this encoding of floating point goes as follows:\n\n    [exponent] [mantissa]\n\nEach of these is the same size their equivalent in IEEE floating point, but are\nin a different format.\n\nWe translate exponents as follows:\n\n    1. The maximum exponent (2 ** 11 - 1) is left unchanged.\n    2. We reorder the remaining exponents so that all of the positive exponents\n       are first, in increasing order, followed by all of the negative\n       exponents in decreasing order (where positive/negative is done by the\n       unbiased exponent e - 1023).\n\nWe translate the mantissa as follows:\n\n    1. If the unbiased exponent is <= 0 we reverse it bitwise.\n    2. If the unbiased exponent is >= 52 we leave it alone.\n    3. If the unbiased exponent is in the range [1, 51] then we reverse the\n       low k bits, where k is 52 - unbiased exponent.\n\nThe low bits correspond to the fractional part of the floating point number.\nReversing it bitwise means that we try to minimize the low bits, which kills\noff the higher powers of 2 in the fraction first.\n"
MAX_EXPONENT = 2047
BIAS = 1023
MAX_POSITIVE_EXPONENT = MAX_EXPONENT - 1 - BIAS

def exponent_key(e: int) -> float:
    pass
ENCODING_TABLE = array('H', sorted(range(MAX_EXPONENT + 1), key=exponent_key))
DECODING_TABLE = array('H', [0]) * len(ENCODING_TABLE)
for i, b in enumerate(ENCODING_TABLE):
    DECODING_TABLE[b] = i
del i, b

def decode_exponent(e: int) -> int:
    """Take an integer and turn it into a suitable floating point exponent
    such that lexicographically simpler leads to simpler floats."""
    pass

def encode_exponent(e: int) -> int:
    """Take a floating point exponent and turn it back into the equivalent
    result from conjecture."""
    pass

def reverse_byte(b: int) -> int:
    pass
REVERSE_BITS_TABLE = bytearray(map(reverse_byte, range(256)))

def reverse64(v: int) -> int:
    """Reverse a 64-bit integer bitwise.

    We do this by breaking it up into 8 bytes. The 64-bit integer is then the
    concatenation of each of these bytes. We reverse it by reversing each byte
    on its own using the REVERSE_BITS_TABLE above, and then concatenating the
    reversed bytes.

    In this case concatenating consists of shifting them into the right
    position for the word and then oring the bits together.
    """
    pass
MANTISSA_MASK = (1 << 52) - 1

def reverse_bits(x: int, n: int) -> int:
    pass

def update_mantissa(unbiased_exponent: int, mantissa: int) -> int:
    pass

def lex_to_float(i: int) -> float:
    pass

def float_to_lex(f: float) -> int:
    pass

def base_float_to_lex(f: float) -> int:
    pass

def is_simple(f: float) -> int:
    pass