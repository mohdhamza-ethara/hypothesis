import datetime
import warnings
from hypothesis.errors import HypothesisDeprecationWarning

def note_deprecation(message: str, *, since: str, has_codemod: bool, stacklevel: int=0) -> None:
    pass