"""Shared language selection. Keep untagged v1.0 arrangements in Chinese."""
import os


def language(book=None):
    code = os.getenv("TAB_LANG") or (book or {}).get("language", "zh")
    if code not in ("zh", "en"):
        raise ValueError("Set language to en or zh.")
    return code


def prepare(book):
    # 'rest' is the public spelling. v1.0 used the Chinese label as a sentinel.
    for bar in book["measures"]:
        bar["chords"] = ["休止" if chord == "rest" else chord for chord in bar["chords"]]
    return language(book) == "en"
