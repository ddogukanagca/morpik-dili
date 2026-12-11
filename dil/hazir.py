"""Hazır komutlar: cagir gerektirmeyen, Morpik'le birlikte gelen fonksiyonlar."""

import random

from dil.degerler import tam_sayi_mi
from dil.hata import MorpikHatasi


def rastgele(degerler, satir):
    """rastgele(1, 10): 1 ile 10 arasında (ikisi de dahil) rastgele tam sayı."""
    if len(degerler) != 2:
        raise MorpikHatasi(satir, "rastgele iki sayı ister: rastgele(1, 10)")
    alt, ust = degerler
    if not (tam_sayi_mi(alt) and tam_sayi_mi(ust)):
        raise MorpikHatasi(satir, "rastgele'ye tam sayılar verilmeli: rastgele(1, 10)")
    if alt > ust:
        raise MorpikHatasi(satir, f"rastgele'de ilk sayı küçük olmalı: rastgele({ust}, {alt}) yaz.")
    return random.randint(alt, ust)


HAZIR_KOMUTLAR = {
    "rastgele": rastgele,
}
