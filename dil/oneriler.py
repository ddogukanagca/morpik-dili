"""Hata mesajlarına öneri ekler: "yz" → "'yaz' mı demek istedin?" """

import difflib

from dil.lexer import ascii_yap

# Başka dillerden alışkanlıkla yazılan kelimeler ve Morpik'teki karşılıkları
YABANCI_KELIMELER = {
    "print": "yaz", "printf": "yaz", "cout": "yaz", "console": "yaz",
    "input": "sor", "scanf": "sor", "cin": "sor",
    "if": "eger", "else": "degilse", "elif": "degilse eger",
    "while": "surece", "for": "tekrarla",
    "def": "fonksiyon", "function": "fonksiyon", "return": "dondur",
    "true": "dogru", "false": "yanlis",
    "and": "ve", "or": "veya", "not": "degil",
    "random": "rastgele", "randint": "rastgele",
}

# Satır başında yazılabilen Morpik kelimeleri
KOMUT_KELIMELERI = ["yaz", "sor", "eger", "degilse", "tekrarla", "surece", "fonksiyon", "dondur", "cagir"]


def oneri(ad, bilinenler):
    """Yanlış yazılmış bir ad için öneri cümlesi döndürür; öneri yoksa boş yazı."""
    if ad.lower() in YABANCI_KELIMELER:
        return f" Morpik'te {ad} yerine {YABANCI_KELIMELER[ad.lower()]} yazılır."
    sade = {ascii_yap(b).lower(): b for b in bilinenler}
    yakinlar = difflib.get_close_matches(ascii_yap(ad).lower(), list(sade), n=1, cutoff=0.6)
    if yakinlar:
        return f" '{sade[yakinlar[0]]}' mı demek istedin?"
    return ""
