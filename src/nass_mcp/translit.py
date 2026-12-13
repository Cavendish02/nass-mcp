"""Transliteration: Buckwalter (lossless, reversible) and a readable romanization."""

from __future__ import annotations

_BW = {
    "ء": "'",
    "آ": "|",
    "أ": ">",
    "ؤ": "&",
    "إ": "<",
    "ئ": "}",
    "ا": "A",
    "ب": "b",
    "ة": "p",
    "ت": "t",
    "ث": "v",
    "ج": "j",
    "ح": "H",
    "خ": "x",
    "د": "d",
    "ذ": "*",
    "ر": "r",
    "ز": "z",
    "س": "s",
    "ش": "$",
    "ص": "S",
    "ض": "D",
    "ط": "T",
    "ظ": "Z",
    "ع": "E",
    "غ": "g",
    "ـ": "_",
    "ف": "f",
    "ق": "q",
    "ك": "k",
    "ل": "l",
    "م": "m",
    "ن": "n",
    "ه": "h",
    "و": "w",
    "ى": "Y",
    "ي": "y",
    "ً": "F",
    "ٌ": "N",
    "ٍ": "K",
    "َ": "a",
    "ُ": "u",
    "ِ": "i",
    "ّ": "~",
    "ْ": "o",
    "ٰ": "`",
    "ٱ": "{",
}
_BW_REV = {v: k for k, v in _BW.items()}

_READABLE = {
    "ء": "'",
    "آ": "aa",
    "أ": "a",
    "ؤ": "'",
    "إ": "i",
    "ئ": "'",
    "ا": "a",
    "ب": "b",
    "ة": "a",
    "ت": "t",
    "ث": "th",
    "ج": "j",
    "ح": "h",
    "خ": "kh",
    "د": "d",
    "ذ": "dh",
    "ر": "r",
    "ز": "z",
    "س": "s",
    "ش": "sh",
    "ص": "s",
    "ض": "d",
    "ط": "t",
    "ظ": "z",
    "ع": "'",
    "غ": "gh",
    "ف": "f",
    "ق": "q",
    "ك": "k",
    "ل": "l",
    "م": "m",
    "ن": "n",
    "ه": "h",
    "و": "w",
    "ى": "a",
    "ي": "y",
    "َ": "a",
    "ُ": "u",
    "ِ": "i",
    "ـ": "",
    "ً": "an",
    "ٌ": "un",
    "ٍ": "in",
    "ْ": "",
    "ٰ": "a",
    "ٱ": "a",
}


def to_buckwalter(text: str) -> str:
    """Arabic -> Buckwalter. Characters outside the table pass through.
    Input must not already contain ASCII letters that collide with the table
    if you need an exact round trip."""
    return "".join(_BW.get(c, c) for c in text)


def from_buckwalter(text: str) -> str:
    return "".join(_BW_REV.get(c, c) for c in text)


def to_readable(text: str) -> str:
    """Arabic -> plain Latin letters for names and slugs. Lossy by design;
    shadda doubles the previous consonant."""
    out: list[str] = []
    for c in text:
        if c == "ّ" and out:
            out.append(out[-1])
        else:
            out.append(_READABLE.get(c, c))
    return "".join(out)


def transliterate(text: str, scheme: str = "readable") -> str:
    if scheme == "buckwalter":
        return to_buckwalter(text)
    if scheme == "readable":
        return to_readable(text)
    raise ValueError("scheme must be 'readable' or 'buckwalter'")
