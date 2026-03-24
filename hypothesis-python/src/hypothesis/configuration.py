import os
import sys
import warnings
from pathlib import Path
import _hypothesis_globals
from hypothesis.errors import HypothesisSideeffectWarning
__hypothesis_home_directory_default = Path.cwd() / '.hypothesis'
__hypothesis_home_directory = None

def set_hypothesis_home_dir(directory: str | Path | None) -> None:
    pass

def storage_directory(*names: str, intent_to_write: bool=True) -> Path:
    pass
_first_postinit_what = None

def check_sideeffect_during_initialization(what: str, *fmt_args: object, is_restart: bool=False) -> None:
    """Called from locations that should not be executed during initialization, for example
    touching disk or materializing lazy/deferred strategies from plugins. If initialization
    is in progress, a warning is emitted.

    Note that computing the repr can take nontrivial time or memory, so we avoid doing so
    unless (and until) we're actually emitting the warning.
    """
    pass

def notice_initialization_restarted(*, warn: bool=True) -> None:
    """Reset _first_postinit_what, so that we don't think we're in post-init. Additionally, if it
    was set that means that there has been a sideeffect that we haven't warned about, so do that
    now (the warning text will be correct, and we also hint that the stacktrace can be improved).
    """
    pass