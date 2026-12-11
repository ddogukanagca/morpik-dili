"""Morpik değerleri: sayı, yazı, doğru/yanlış. Türünü bulmak ve ekranda göstermek."""

import re


def sayi_mi(deger):
    # Python'da True ve False da sayı sayılır; Morpik'te sayılmaz.
    return isinstance(deger, (int, float)) and not isinstance(deger, bool)


def tam_sayi_mi(deger):
    return isinstance(deger, int) and not isinstance(deger, bool)


def tur_adi(deger):
    if isinstance(deger, bool):
        return "doğru/yanlış"
    if isinstance(deger, str):
        return "yazı"
    return "sayı"


def metne_cevir(deger):
    """Bir değeri ekranda görünecek hâline çevirir: 3.0 → "3", 0.1 + 0.2 → "0.3", dogru → "doğru"."""
    if isinstance(deger, str):
        return deger
    if isinstance(deger, bool):
        return "doğru" if deger else "yanlış"
    if isinstance(deger, float):
        if deger.is_integer():
            return str(int(deger))
        return repr(round(deger, 10))
    return str(deger)


def gosterim(deger):
    """Hata mesajlarında değeri gösterir; yazılar tırnaklı görünür."""
    if isinstance(deger, str):
        return f'"{deger}"'
    return metne_cevir(deger)


_TAM_SAYI = re.compile(r"-?\d{1,1000}", re.ASCII)
_ONDALIK = re.compile(r"-?\d{1,300}[.,]\d{1,300}", re.ASCII)


def cevabi_coz(metin):
    """sor'a verilen cevap sayıya benziyorsa sayı yapar: "18" → 18, "3,5" → 3.5
    Yalnız düz rakamlar sayı sayılır; "1e5", "1_000", "nan" gibi yazılar yazı kalır."""
    metin = (metin or "").strip()
    if _TAM_SAYI.fullmatch(metin):
        return int(metin)
    if _ONDALIK.fullmatch(metin):
        return float(metin.replace(",", "."))
    return metin
