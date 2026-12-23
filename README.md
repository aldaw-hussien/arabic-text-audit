# arabic-text-audit

Clean Arabic text and find texts that are repeated, or nearly repeated, in a
dataset. It needs only Python 3.9 or later, with no other packages.

The same Arabic sentence can be written with or without diacritics, with
different forms of alef, or with stretched letters. A plain comparison misses
these repeats. This tool normalises the texts first and then compares their
character n-grams.

## Install

```bash
pip install -e .
```

## Command line

Find similar texts inside one file:

```bash
arabic-text-audit examples/sample.csv --column text
```

Find texts in one file that also appear in another:

```bash
arabic-text-audit first.csv second.csv --column text --threshold 0.8
```

Without `--column`, each line of the file is one text. The result is CSV with
the two positions (counted from 0), the similarity and both texts.

## Python

```python
from arabic_text_audit import find_duplicates, group_duplicates, normalize

normalize("السَّلامُ عَلَيْكُم")  # "السلام عليكم"

texts = ["كتاب جميل جدا", "الطقس بارد", "كِتابٌ جمـيل جداً"]
matches = find_duplicates(texts, threshold=0.8)
group_duplicates(matches)  # [[0, 2]]
```

## How it works

1. **Normalisation.** Each step can be switched on or off with
   `NormalizeOptions`. Merging ى with ي, and ة with ه, can join different words,
   so it is off by default and used only when texts are compared.
2. **Similarity.** Each text becomes a set of character 4-grams. Two texts are
   similar when the Jaccard similarity of their sets reaches the threshold.
3. **Search.** An index of n-grams limits the comparison to texts that share at
   least one n-gram. The result is the same as comparing every pair.

## Limits

- It finds texts with similar wording. It does not find paraphrases.
- Very short texts can match by chance; check them by hand.
- The best threshold depends on the data. Look at a sample of matches before
  removing anything.
- The search is exact, so very large datasets will be slow.

## Tests

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT
