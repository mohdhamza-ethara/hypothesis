import operator
import re
from hypothesis.errors import InvalidArgument
from hypothesis.internal import charmap
from hypothesis.strategies._internal.lazy import unwrap_strategies
from hypothesis.strategies._internal.strings import OneCharStringStrategy
try:
    import re._constants as sre
    import re._parser as sre_parse
    ATOMIC_GROUP = sre.ATOMIC_GROUP
    POSSESSIVE_REPEAT = sre.POSSESSIVE_REPEAT
except ImportError:
    import sre_constants as sre
    import sre_parse
    ATOMIC_GROUP = object()
    POSSESSIVE_REPEAT = object()
from hypothesis import reject, strategies as st
from hypothesis.internal.charmap import as_general_categories, categories
from hypothesis.internal.compat import add_note, int_to_byte
UNICODE_CATEGORIES = set(categories())
SPACE_CHARS = set(' \t\n\r\x0c\x0b')
UNICODE_SPACE_CHARS = SPACE_CHARS | set('\x1c\x1d\x1e\x1f\x85')
UNICODE_DIGIT_CATEGORIES = {'Nd'}
UNICODE_SPACE_CATEGORIES = set(as_general_categories(['Z']))
UNICODE_LETTER_CATEGORIES = set(as_general_categories(['L']))
UNICODE_WORD_CATEGORIES = set(as_general_categories(['L', 'N']))
BYTES_ALL = {int_to_byte(i) for i in range(256)}
BYTES_DIGIT = {b for b in BYTES_ALL if re.match(b'\\d', b)}
BYTES_SPACE = {b for b in BYTES_ALL if re.match(b'\\s', b)}
BYTES_WORD = {b for b in BYTES_ALL if re.match(b'\\w', b)}
BYTES_LOOKUP = {sre.CATEGORY_DIGIT: BYTES_DIGIT, sre.CATEGORY_SPACE: BYTES_SPACE, sre.CATEGORY_WORD: BYTES_WORD, sre.CATEGORY_NOT_DIGIT: BYTES_ALL - BYTES_DIGIT, sre.CATEGORY_NOT_SPACE: BYTES_ALL - BYTES_SPACE, sre.CATEGORY_NOT_WORD: BYTES_ALL - BYTES_WORD}
GROUP_CACHE_STRATEGY: st.SearchStrategy[dict] = st.shared(st.builds(dict), key='hypothesis.regex.group_cache')

class IncompatibleWithAlphabet(InvalidArgument):
    pass

@st.composite
def update_group(draw, group_name, strategy):
    pass

@st.composite
def reuse_group(draw, group_name):
    pass

@st.composite
def group_conditional(draw, group_name, if_yes, if_no):
    pass

@st.composite
def clear_cache_after_draw(draw, base_strategy):
    pass

def chars_not_in_alphabet(alphabet, string):
    pass

class Context:
    __slots__ = ['flags']

    def __init__(self, flags):
        self.flags = flags

class CharactersBuilder:
    """Helper object that allows to configure `characters` strategy with
    various unicode categories and characters. Also allows negation of
    configured set.

    :param negate: If True, configure :func:`hypothesis.strategies.characters`
        to match anything other than configured character set
    :param flags: Regex flags. They affect how and which characters are matched
    """

    def __init__(self, *, negate=False, flags=0, alphabet):
        self._categories = set()
        self._whitelist_chars = set()
        self._blacklist_chars = set()
        self._negate = negate
        self._ignorecase = flags & re.IGNORECASE
        self.code_to_char = chr
        self._alphabet = unwrap_strategies(alphabet)
        if flags & re.ASCII:
            self._alphabet = OneCharStringStrategy(self._alphabet.intervals & charmap.query(max_codepoint=127))

    @property
    def strategy(self):
        """Returns resulting strategy that generates configured char set."""
        pass

    def add_category(self, category):
        """Update unicode state to match sre_parse object ``category``."""
        pass

    def add_char(self, c):
        """Add given char to the whitelist."""
        pass

class BytesBuilder(CharactersBuilder):

    def __init__(self, *, negate=False, flags=0):
        self._whitelist_chars = set()
        self._blacklist_chars = set()
        self._negate = negate
        self._alphabet = None
        self._ignorecase = flags & re.IGNORECASE
        self.code_to_char = int_to_byte

    @property
    def strategy(self):
        """Returns resulting strategy that generates configured char set."""
        pass

    def add_category(self, category):
        """Update characters state to match sre_parse object ``category``."""
        pass

@st.composite
def maybe_pad(draw, regex, strategy, left_pad_strategy, right_pad_strategy):
    """Attempt to insert padding around the result of a regex draw while
    preserving the match."""
    pass

def base_regex_strategy(regex, parsed=None, alphabet=None):
    pass

def regex_strategy(regex, fullmatch, *, alphabet, _temp_jsonschema_hack_no_end_newline=False):
    pass

def _strategy(codes, context, is_unicode, *, alphabet):
    """Convert SRE regex parse tree to strategy that generates strings matching
    that regex represented by that parse tree.

    `codes` is either a list of SRE regex elements representations or a
    particular element representation. Each element is a tuple of element code
    (as string) and parameters. E.g. regex 'ab[0-9]+' compiles to following
    elements:

        [
            (LITERAL, 97),
            (LITERAL, 98),
            (MAX_REPEAT, (1, 4294967295, [
                (IN, [
                    (RANGE, (48, 57))
                ])
            ]))
        ]

    The function recursively traverses regex element tree and converts each
    element to strategy that generates strings that match that element.

    Context stores
    1. List of groups (for backreferences)
    2. Active regex flags (e.g. IGNORECASE, DOTALL, UNICODE, they affect
       behavior of various inner strategies)
    """
    pass