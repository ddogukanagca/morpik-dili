"""Morpik değerleri: sayı, yazı, doğru/yanlış. Türünü bulmak ve ekranda göstermek."""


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


def cevabi_coz(metin):
    """sor'a verilen cevap sayıya benziyorsa sayı yapar: "18" → 18, "3,5" → 3.5"""
    metin = (metin or "").strip()
    duz = metin.replace(",", ".", 1) if metin.count(",") == 1 and "." not in metin else metin
    try:
        return int(duz)
    except ValueError:
        pass
    try:
        sayi = float(duz)
    except ValueError:
        return metin
    if sayi != sayi or sayi in (float("inf"), float("-inf")):  # "nan", "inf" gibi yazılar yazı kalsın
        return metin
    return sayi
