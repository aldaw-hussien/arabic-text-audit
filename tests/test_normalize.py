import pytest

from arabic_text_audit import MATCHING, NormalizeOptions, normalize


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("السَّلامُ عَلَيْكُم", "السلام عليكم"),
        ("جمـــيل", "جميل"),
        ("أحمد إلى آخر", "احمد الى اخر"),
        ("سنة ٢٠٢٦", "سنة 2026"),
        ("رااااائع", "راائع"),
        ("انظر https://example.com الآن", "انظر الان"),
        ("شكرا @user_1 لك", "شكرا لك"),
        ("  نص \n\t آخر ", "نص اخر"),
        ("", ""),
    ],
)
def test_defaults(raw, expected):
    assert normalize(raw) == expected


def test_risky_merges_are_off_by_default():
    assert normalize("على مدرسة") == "على مدرسة"
    assert normalize("على مدرسة", MATCHING) == "علي مدرسه"


def test_repeated_digits_and_email_are_kept():
    assert normalize("1000 a@b.com") == "1000 a@b.com"


def test_options_can_be_switched_off():
    options = NormalizeOptions(remove_diacritics=False, unify_alef=False)
    assert normalize("أَب", options) == "أَب"


@pytest.mark.parametrize("options", [NormalizeOptions(), MATCHING])
def test_idempotent(options):
    once = normalize("أهلاً!!! بـكم في مدرسةٍ جمييييلة ٣", options)
    assert normalize(once, options) == once


def test_rejects_non_text():
    with pytest.raises(TypeError):
        normalize(None)
