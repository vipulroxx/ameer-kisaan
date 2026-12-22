"""The words of the videos in any recorded language. pages.py holds Hindi and English; others are pages_<code>.py."""
import csv
import importlib
from functools import lru_cache
from pathlib import Path

from pages import PAGES
from pages import TITLES as BASE_TITLES

LANGS = ("hi", "en", "bn")
SCRIPT = {"hi": "[\u0900-\u0963\u0966-\u097f]", "bn": "[\u0980-\u09ff]", "en": "^[^\u0900-\u0963\u0966-\u09ff]*$"}


@lru_cache
def _more(lang):
    m = importlib.import_module(f"pages_{lang}")
    for page, lines in PAGES.items():
        if len(m.PAGES[page]) != len(lines):
            raise SystemExit(f"pages_{lang}.py: {page} has {len(m.PAGES[page])} lines, pages.py has {len(lines)}")
    sheet = Path(__file__).resolve().parents[2] / "translations" / f"{lang}.csv"
    both, hindi, english = {}, {}, {}
    for r in csv.DictReader(sheet.open(encoding="utf-8-sig")):
        both[r["hindi"], r["english"]] = hindi[r["hindi"]] = english[r["english"]] = r["translation"]
    return m, both, hindi, english


def line(page, n, lang):
    return PAGES[page][n][lang == "en"] if lang in ("hi", "en") else _more(lang)[0].PAGES[page][n]


def title(page, lang):
    return BASE_TITLES[page][lang == "en"] if lang in ("hi", "en") else _more(lang)[0].TITLES[page]


def brand(lang):
    return {"hi": "अमीर किसान · वीडियो गाइड", "en": "Ameer Kisaan · Video guide"}.get(lang) or _more(lang)[0].BRAND


def word(hi, en, lang):
    """A word on a button, or something typed: as the app writes it in this language."""
    if lang in ("hi", "en"):
        return hi if lang == "hi" else en
    m, both, hindi, english = _more(lang)
    out = m.WORDS.get(en) or both.get((hi, en)) or hindi.get(hi) or english.get(en)
    if not out:
        raise KeyError(f"no {lang} for {en!r}: add it to pages_{lang}.WORDS")
    return out
