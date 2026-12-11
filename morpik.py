"""Morpik dili: parçaları birbirine bağlar.

kod → lexer (jetonlar) → parser (ağaç) → yorumlayıcı (çıktı)

Terminalden denemek için:  py morpik.py ornekler/merhaba.mp
"""

import sys

from dil.hata import MorpikHatasi
from dil.lexer import parcala
from dil.parser import agac_kur
from dil.yorumlayici import Yorumlayici


def calistir(kod, sor=None, yaz=None):
    """Kodu çalıştırır. Sonucu sade bir sözlük olarak döndürür:
    {"cikti": [satırlar], "hata": None ya da {"satir": 3, "mesaj": "..."}}

    sor: soruyu alıp cevabı döndüren fonksiyon (verilmezse cevap boş sayılır).
    yaz: her çıktı satırı yazıldığı anda çağrılır (isteğe bağlı; site için).
    """
    cikti = []

    def satir_yaz(metin):
        cikti.append(metin)
        if yaz:
            yaz(metin)

    try:
        program = agac_kur(parcala(kod))
        Yorumlayici(yaz=satir_yaz, sor=sor or (lambda soru: "")).calistir(program)
    except MorpikHatasi as hata:
        return {"cikti": cikti, "hata": {"satir": hata.satir, "mesaj": hata.mesaj}}
    except RecursionError:
        mesaj = "Program çok derine indi (çok fazla iç içe işlem ya da çağrı)."
        return {"cikti": cikti, "hata": {"satir": None, "mesaj": mesaj}}
    except Exception as hata:  # Morpik'in kendi hatası: kullanıcıya yine de düzgün bir mesaj ver
        mesaj = f"Morpik'in içinde beklenmedik bir sorun çıktı ({type(hata).__name__})."
        return {"cikti": cikti, "hata": {"satir": None, "mesaj": mesaj}}
    return {"cikti": cikti, "hata": None}


def _terminalden_sor(soru):
    try:
        return input(soru + " ")
    except EOFError:  # cevap gelmedi (Ctrl+Z ya da dosya bitti)
        return None


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        print("Kullanım: py morpik.py dosya.mp")
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as dosya:
        kod = dosya.read()
    sonuc = calistir(kod, sor=_terminalden_sor, yaz=print)
    hata = sonuc["hata"]
    if hata:
        yer = f"{hata['satir']}. satırda hata" if hata["satir"] else "Hata"
        print(f"{yer}: {hata['mesaj']}")
        sys.exit(1)
