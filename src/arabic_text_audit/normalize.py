"""Configurable normalisation for Arabic text."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

# Short vowels, tanwin, shadda, sukun, superscript alef and Quranic marks.
_DIACRITICS = re.compile("[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06dc\u06df-\u06e8\u06ea-\u06ed]")
_TATWEEL = "\u0640"
_INVISIBLE = re.compile("[\u200b-\u200f\u202a-\u202e\u2060\u2066-\u2069\ufeff]")
_URL = re.compile(r"(?:https?://|www\.)\S+", re.IGNORECASE)
_MENTION = re.compile(r"(?<!\w)@\w+")
_ALEF = re.compile("[\u0622\u0623\u0625\u0671]")
_REPEATS = re.compile(r"([^\W\d_])\1{2,}")
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


@dataclass(frozen=True)
class NormalizeOptions:
    """Switches for :func:`normalize`.

    The defaults remove marks that rarely change meaning. The letter-merging
    steps (``unify_alef``, ``unify_yeh``, ``unify_teh_marbuta``) can merge
    different words, so the last two are off by default.
    """

    remove_diacritics: bool = True
    remove_tatweel: bool = True
    unify_alef: bool = True
    unify_yeh: bool = False
    unify_teh_marbuta: bool = False
    western_digits: bool = True
    remove_urls: bool = True
    remove_mentions: bool = True
    remove_punctuation: bool = False
    shorten_repeats: bool = True


#: Aggressive settings, meant for comparing texts and not for training models.
MATCHING = NormalizeOptions(
    unify_yeh=True, unify_teh_marbuta=True, remove_punctuation=True
)


def normalize(text: str, options: NormalizeOptions = NormalizeOptions()) -> str:
    """Return a normalised copy of ``text``."""
    if not isinstance(text, str):
        raise TypeError(f"text must be str, not {type(text).__name__}")

    text = unicodedata.normalize("NFKC", text)
    text = _INVISIBLE.sub("", text)
    if options.remove_urls:
        text = _URL.sub(" ", text)
    if options.remove_mentions:
        text = _MENTION.sub(" ", text)
    if options.remove_diacritics:
        text = _DIACRITICS.sub("", text)
    if options.remove_tatweel:
        text = text.replace(_TATWEEL, "")
    if options.unify_alef:
        text = _ALEF.sub("\u0627", text)
    if options.unify_yeh:
        text = text.replace("\u0649", "\u064a")
    if options.unify_teh_marbuta:
        text = text.replace("\u0629", "\u0647")
    if options.western_digits:
        text = text.translate(_DIGITS)
    if options.shorten_repeats:
        text = _REPEATS.sub(r"\1\1", text)
    if options.remove_punctuation:
        text = "".join(
            " " if unicodedata.category(c)[0] in "PS" else c for c in text
        )
    return " ".join(text.split())
