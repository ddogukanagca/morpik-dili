"""Ağacın düğümleri: parser kodu bu parçalardan bir ağaç olarak kurar.

Örnek: yaz 2 + 3 * 4

    YazKomutu
      └ IkiliIslem(+)
          ├ Sayi(2)
          └ IkiliIslem(*)
              ├ Sayi(3)
              └ Sayi(4)
"""

from dataclasses import dataclass


@dataclass
class Sayi:
    deger: object  # int ya da float
    satir: int


@dataclass
class Yazi:
    deger: str
    satir: int


@dataclass
class Eksi:
    """Başa gelen eksi: -5, -(2 + 3)"""

    ifade: object
    satir: int


@dataclass
class IkiliIslem:
    """İki değer arasında işlem: sol + sag, sol * sag ..."""

    sol: object
    isaret: str
    sag: object
    satir: int


@dataclass
class YazKomutu:
    ifade: object
    satir: int


@dataclass
class Program:
    komutlar: list
