"""Lexer: kodu harf harf okur ve küçük parçalara (jetonlara) ayırır.

Örnek: yaz 3 + 4  →  [ANAHTAR yaz] [SAYI 3] [ISARET +] [SAYI 4]
"""

from dataclasses import dataclass

from dil.hata import MorpikHatasi

ANAHTAR_KELIMELER = {"yaz"}
ISARETLER = "+-*/%()"
RAKAMLAR = "0123456789"


@dataclass
class Jeton:
    tur: str  # SAYI, YAZI, KELIME, ANAHTAR, ISARET, SATIR_SONU, SON
    deger: object
    satir: int


def parcala(kod):
    """Kodu jeton listesine çevirir. Liste her zaman SON jetonuyla biter."""
    jetonlar = []
    satir = 1
    i = 0
    while i < len(kod):
        harf = kod[i]

        if harf == "\n":
            jetonlar.append(Jeton("SATIR_SONU", "\n", satir))
            satir += 1
            i += 1

        elif harf in " \t\r":
            i += 1

        elif harf == "#":  # not satırı: satır sonuna kadar atla
            while i < len(kod) and kod[i] != "\n":
                i += 1

        elif harf in RAKAMLAR:
            bas = i
            while i < len(kod) and (kod[i] in RAKAMLAR or kod[i] == "."):
                i += 1
            metin = kod[bas:i]
            if metin.count(".") > 1 or metin.endswith("."):
                raise MorpikHatasi(satir, f"'{metin}' geçerli bir sayı değil.")
            deger = float(metin) if "." in metin else int(metin)
            jetonlar.append(Jeton("SAYI", deger, satir))

        elif harf == '"':
            son = kod.find('"', i + 1)
            satir_sonu = kod.find("\n", i + 1)
            if son == -1 or (satir_sonu != -1 and satir_sonu < son):
                raise MorpikHatasi(satir, 'Yazının sonundaki " işareti eksik.')
            jetonlar.append(Jeton("YAZI", kod[i + 1 : son], satir))
            i = son + 1

        elif harf.isalpha() or harf == "_":
            bas = i
            while i < len(kod) and (kod[i].isalnum() or kod[i] == "_"):
                i += 1
            kelime = kod[bas:i]
            tur = "ANAHTAR" if kelime in ANAHTAR_KELIMELER else "KELIME"
            jetonlar.append(Jeton(tur, kelime, satir))

        elif harf in ISARETLER:
            jetonlar.append(Jeton("ISARET", harf, satir))
            i += 1

        else:
            raise MorpikHatasi(satir, f"'{harf}' işaretini tanımıyorum.")

    jetonlar.append(Jeton("SON", None, satir))
    return jetonlar
