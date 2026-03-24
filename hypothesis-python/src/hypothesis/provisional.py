"""This module contains various provisional APIs and strategies.

It is intended for internal use, to ease code reuse, and is not stable.
Point releases may move or break the contents at any time!

Internet strategies should conform to :rfc:`3986` or the authoritative
definitions it links to.  If not, report the bug!
"""
import string
from functools import lru_cache
from importlib import resources
from hypothesis import strategies as st
from hypothesis.errors import InvalidArgument
from hypothesis.internal.conjecture import utils as cu
from hypothesis.internal.conjecture.data import ConjectureData
from hypothesis.strategies import DrawFn
from hypothesis.strategies._internal.utils import defines_strategy
URL_SAFE_CHARACTERS = frozenset(string.ascii_letters + string.digits + "$-_.+!*'(),~")
FRAGMENT_SAFE_CHARACTERS = URL_SAFE_CHARACTERS | {'?', '/'}

@lru_cache(maxsize=1)
def get_top_level_domains() -> tuple[str, ...]:
    pass

@st.composite
def _recase_randomly(draw: DrawFn, tld: str) -> str:
    pass

class DomainNameStrategy(st.SearchStrategy[str]):

    @staticmethod
    def clean_inputs(minimum: int, maximum: int, value: int | None, variable_name: str) -> int:
        pass

    def __init__(self, max_length: int | None=None, max_element_length: int | None=None) -> None:
        """
        A strategy for :rfc:`1035` fully qualified domain names.

        The upper limit for max_length is 255 in accordance with :rfc:`1035#section-2.3.4`
        The lower limit for max_length is 4, corresponding to a two letter domain
        with a single letter subdomain.
        The upper limit for max_element_length is 63 in accordance with :rfc:`1035#section-2.3.4`
        The lower limit for max_element_length is 1 in accordance with :rfc:`1035#section-2.3.4`
        """
        max_length = self.clean_inputs(4, 255, max_length, 'max_length')
        max_element_length = self.clean_inputs(1, 63, max_element_length, 'max_element_length')
        super().__init__()
        self.max_length = max_length
        self.max_element_length = max_element_length
        if self.max_element_length == 1:
            label_regex = '[a-zA-Z]'
        elif self.max_element_length == 2:
            label_regex = '[a-zA-Z][a-zA-Z0-9]?'
        else:
            maximum_center_character_pattern_repetitions = self.max_element_length - 2
            label_regex = '[a-zA-Z]([a-zA-Z0-9\\-]{0,%d}[a-zA-Z0-9])?' % (maximum_center_character_pattern_repetitions,)
        self.domain_strategy = st.sampled_from(get_top_level_domains()).filter(lambda tld: len(tld) + 2 <= self.max_length).flatmap(_recase_randomly)
        self.elem_strategy = st.from_regex(label_regex, fullmatch=True).filter(lambda label: len(label) < 4 or label[2:4] != '--')

    def do_draw(self, data: ConjectureData) -> str:
        pass

@defines_strategy(force_reusable_values=True)
def domains(*, max_length: int=255, max_element_length: int=63) -> st.SearchStrategy[str]:
    """Generate :rfc:`1035` compliant fully qualified domain names."""
    pass
_url_fragments_strategy = st.lists(st.builds(lambda char, encode: f'%{ord(char):02X}' if encode or char not in FRAGMENT_SAFE_CHARACTERS else char, st.characters(min_codepoint=0, max_codepoint=255), st.booleans()), min_size=1).map(''.join).map('#{}'.format)

@defines_strategy(force_reusable_values=True)
def urls() -> st.SearchStrategy[str]:
    """A strategy for :rfc:`3986`, generating http/https URLs.

    The generated URLs could, at least in theory, be passed to an HTTP client
    and fetched.

    """
    pass