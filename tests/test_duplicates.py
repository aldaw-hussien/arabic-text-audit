import random

import pytest

from arabic_text_audit import (
    MATCHING,
    char_ngrams,
    find_duplicates,
    find_overlap,
    group_duplicates,
    normalize,
)
from arabic_text_audit.cli import main

A = "ذهبت اليوم إلى المكتبة وقرأت كتابا جميلا"
A_VARIANT = "ذَهَبْتُ اليومَ الى المكتبة، وقرأت كتاباً جميلاً!"
B = "الطقس بارد جدا في الشتاء"


def test_variants_match_exactly():
    matches = find_duplicates([A, B, A_VARIANT])
    assert [(m.left, m.right) for m in matches] == [(0, 2)]
    assert matches[0].similarity == 1.0


def test_small_edit_is_a_near_duplicate():
    (match,) = find_duplicates([A, A + " جدا"])
    assert 0.8 <= match.similarity < 1


def test_empty_texts_never_match():
    assert find_duplicates(["", "", "!!!", "@user"]) == []


def test_overlap_uses_positions_in_each_list():
    (match,) = find_overlap([B, A], [A_VARIANT])
    assert (match.left, match.right) == (1, 0)


def test_groups():
    matches = find_duplicates([A, B, A_VARIANT, B, A])
    assert group_duplicates(matches) == [[0, 2, 4], [1, 3]]


def test_same_result_as_comparing_every_pair():
    rng = random.Random(0)
    words = A.split() + B.split()
    texts = [" ".join(rng.choices(words, k=rng.randint(1, 6))) for _ in range(150)]
    grams = [char_ngrams(normalize(t, MATCHING)) for t in texts]
    expected = [
        (i, j)
        for i in range(len(texts))
        for j in range(i + 1, len(texts))
        if len(grams[i] & grams[j]) / len(grams[i] | grams[j]) >= 0.5
    ]
    assert expected
    assert [(m.left, m.right) for m in find_duplicates(texts, 0.5)] == expected


@pytest.mark.parametrize("threshold", [0, -1, 1.1])
def test_bad_threshold(threshold):
    with pytest.raises(ValueError):
        find_duplicates([A], threshold)


def test_cli_csv(tmp_path, capsys):
    path = tmp_path / "data.csv"
    path.write_text(f'id,text\n1,{A}\n2,{B}\n3,"{A_VARIANT}"\n', encoding="utf-8")
    assert main([str(path), "--column", "text"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 2
    assert lines[1].startswith("0,2,1.000,")


def test_cli_missing_column(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("id\n1\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="no column"):
        main([str(path), "--column", "text"])
