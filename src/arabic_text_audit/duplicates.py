"""Exact and near-duplicate detection based on character n-grams."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Iterable, Sequence

from .normalize import MATCHING, NormalizeOptions, normalize


@dataclass(frozen=True)
class Match:
    """Two similar texts, given by position, and their Jaccard similarity."""

    left: int
    right: int
    similarity: float


def char_ngrams(text: str, n: int = 4) -> frozenset[str]:
    """Return the set of character n-grams; a short text is one n-gram."""
    if n < 1:
        raise ValueError("n must be at least 1")
    if not text:
        return frozenset()
    if len(text) <= n:
        return frozenset([text])
    return frozenset(text[i : i + n] for i in range(len(text) - n + 1))


def _prepare(
    texts: Iterable[str], options: NormalizeOptions, n: int
) -> list[frozenset[str]]:
    return [char_ngrams(normalize(t, options), n) for t in texts]


def _check_threshold(threshold: float) -> None:
    if not 0 < threshold <= 1:
        raise ValueError("threshold must be greater than 0 and at most 1")


def _compare(
    grams: frozenset[str],
    index: dict[str, list[int]],
    sizes: Sequence[int],
    threshold: float,
) -> list[tuple[int, float]]:
    shared: Counter[int] = Counter()
    for gram in grams:
        shared.update(index.get(gram, ()))
    found = []
    for other, common in shared.items():
        similarity = common / (len(grams) + sizes[other] - common)
        if similarity >= threshold:
            found.append((other, similarity))
    return sorted(found)


def find_duplicates(
    texts: Sequence[str],
    threshold: float = 0.8,
    n: int = 4,
    options: NormalizeOptions = MATCHING,
) -> list[Match]:
    """Find similar pairs within one collection.

    Texts that are empty after normalisation are never matched.
    """
    _check_threshold(threshold)
    prepared = _prepare(texts, options, n)
    sizes = [len(g) for g in prepared]
    index: dict[str, list[int]] = defaultdict(list)
    matches = []
    for i, grams in enumerate(prepared):
        for j, similarity in _compare(grams, index, sizes, threshold):
            matches.append(Match(j, i, similarity))
        for gram in grams:
            index[gram].append(i)
    return sorted(matches, key=lambda m: (m.left, m.right))


def find_overlap(
    left: Sequence[str],
    right: Sequence[str],
    threshold: float = 0.8,
    n: int = 4,
    options: NormalizeOptions = MATCHING,
) -> list[Match]:
    """Find texts in ``left`` that are similar to texts in ``right``."""
    _check_threshold(threshold)
    right_grams = _prepare(right, options, n)
    sizes = [len(g) for g in right_grams]
    index: dict[str, list[int]] = defaultdict(list)
    for j, grams in enumerate(right_grams):
        for gram in grams:
            index[gram].append(j)
    return [
        Match(i, j, similarity)
        for i, grams in enumerate(_prepare(left, options, n))
        for j, similarity in _compare(grams, index, sizes, threshold)
    ]


def group_duplicates(matches: Iterable[Match]) -> list[list[int]]:
    """Join matches from :func:`find_duplicates` into groups of positions."""
    parent: dict[int, int] = {}

    def root(x: int) -> int:
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for match in matches:
        a, b = root(match.left), root(match.right)
        if a != b:
            parent[max(a, b)] = min(a, b)
    groups: dict[int, list[int]] = defaultdict(list)
    for x in sorted(parent):
        groups[root(x)].append(x)
    return list(groups.values())
