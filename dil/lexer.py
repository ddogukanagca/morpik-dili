"""Lexer: kodu harf harf okur ve küçük parçalara (jetonlara) ayırır.

Örnek: yaz 3 + 4  →  [ANAHTAR yaz] [SAYI 3] [ISARET +] [SAYI 4]
"""

from dataclasses import dataclass

from dil.hata import MorpikHatasi

# Morpik'in kendi kelimeleri. Türkçe harfli yazılırsa da tanınır: eğer → eger
ANAHTAR_KELIMELER = {
    "yaz", "sor",
    "eger", "degilse", "tekrarla", "surece",
    "fonksiyon", "dondur", "cagir",
    "ve", "veya", "degil", "dogru", "yanlis",
}
IKI_HARFLI_ISARETLER = {"==", "!=", "<=", ">="}
TEK_HARFLI_ISARETLER = "+-*/%()<>={},"
RAKAMLAR = "0123456789"

# Başka dillerden alışkanlıkla yazılan işaretler için ipuçları
TANIDIK_YANLISLAR = {
    "'": 'Yazılar çift tırnakla yazılır: "selam"',
    "!": "Eşit değil için != , tersini almak için degil yaz.",
    "&": "Morpik'te & yerine ve yazılır.",
    "|": "Morpik'te | yerine veya yazılır.",
    ";": "Satır sonuna ; konmaz; her komut kendi satırında biter.",
    ".": "Ondalık sayılar 0.5 gibi, başta rakamla yazılır.",
    "[": "Listeler Morpik'te henüz yok.",
    "]": "Listeler Morpik'te henüz yok.",
}

_TURKCE_HARFLER = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")


def ascii_yap(kelime):
    """Türkçe harfleri düz harfe çevirir: çağır → cagir"""
    return kelime.translate(_TURKCE_HARFLER)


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
            if i < len(kod) and (kod[i].isalpha() or kod[i] == "_"):
                son = i
                while son < len(kod) and (kod[son].isalnum() or kod[son] == "_"):
                    son += 1
                raise MorpikHatasi(satir, f"'{kod[bas:son]}': değişken adları rakamla başlayamaz.")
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
            if ascii_yap(kelime) in ANAHTAR_KELIMELER:
                jetonlar.append(Jeton("ANAHTAR", ascii_yap(kelime), satir))
            else:
                jetonlar.append(Jeton("KELIME", kelime, satir))

        elif kod[i : i + 2] in IKI_HARFLI_ISARETLER:
            jetonlar.append(Jeton("ISARET", kod[i : i + 2], satir))
            i += 2

        elif harf in TEK_HARFLI_ISARETLER:
            jetonlar.append(Jeton("ISARET", harf, satir))
            i += 1

        else:
            ipucu = TANIDIK_YANLISLAR.get(harf, "")
            raise MorpikHatasi(satir, f"'{harf}' işaretini tanımıyorum. {ipucu}".strip())

    jetonlar.append(Jeton("SON", None, satir))
    return jetonlar
