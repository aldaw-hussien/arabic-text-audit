"""Small tools for cleaning Arabic text and finding repeated texts."""

from .duplicates import (
    Match,
    char_ngrams,
    find_duplicates,
    find_overlap,
    group_duplicates,
)
from .normalize import MATCHING, NormalizeOptions, normalize

__version__ = "0.1.0"
__all__ = [
    "MATCHING",
    "Match",
    "NormalizeOptions",
    "char_ngrams",
    "find_duplicates",
    "find_overlap",
    "group_duplicates",
    "normalize",
]
