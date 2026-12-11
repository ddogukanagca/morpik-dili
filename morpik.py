"""Morpik dili: parçaları birbirine bağlar.

kod → lexer (jetonlar) → parser (ağaç) → yorumlayıcı (çıktı)

Terminalden denemek için:  py morpik.py ornekler/merhaba.mp
"""

import sys

from dil.hata import MorpikHatasi
from dil.lexer import parcala
from dil.parser import agac_kur
from dil.yorumlayici import Yorumlayici


def calistir(kod):
    """Kodu çalıştırır. Sonucu sade bir sözlük olarak döndürür:
    {"cikti": [satırlar], "hata": None ya da {"satir": 3, "mesaj": "..."}}
    """
    cikti = []
    try:
        program = agac_kur(parcala(kod))
        Yorumlayici(yaz=cikti.append).calistir(program)
    except MorpikHatasi as hata:
        return {"cikti": cikti, "hata": {"satir": hata.satir, "mesaj": hata.mesaj}}
    return {"cikti": cikti, "hata": None}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        print("Kullanım: py morpik.py dosya.mp")
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as dosya:
        sonuc = calistir(dosya.read())
    for satir in sonuc["cikti"]:
        print(satir)
    if sonuc["hata"]:
        print(f"{sonuc['hata']['satir']}. satırda hata: {sonuc['hata']['mesaj']}")
        sys.exit(1)
