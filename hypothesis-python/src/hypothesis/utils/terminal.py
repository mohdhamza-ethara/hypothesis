import os
from typing import Literal

def guess_background_color() -> Literal['light', 'dark', 'unknown']:
    """Returns one of "dark", "light", or "unknown".

    This is basically just guessing, but better than always guessing "dark"!
    See also https://stackoverflow.com/questions/2507337/ and
    https://unix.stackexchange.com/questions/245378/
    """
    pass