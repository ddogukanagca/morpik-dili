"""Ağacın düğümleri: parser kodu bu parçalardan bir ağaç olarak kurar.

Örnek: yaz 2 + 3 * 4

    YazKomutu
      └ IkiliIslem(+)
          ├ Sayi(2)
          └ IkiliIslem(*)
              ├ Sayi(3)
              └ Sayi(4)

Her düğüm hangi satırdan geldiğini bilir; hata mesajları bu sayede satır gösterir.
"""

from dataclasses import dataclass

# ---------- değerler ve işlemler (ifadeler) ----------


@dataclass
class Sayi:
    deger: object  # int ya da float
    satir: int


@dataclass
class Yazi:
    deger: str
    satir: int


@dataclass
class Mantiksal:
    """dogru ya da yanlis"""

    deger: bool
    satir: int


@dataclass
class Degisken:
    """Bir değişkenin değerini okumak: yaz yas"""

    ad: str
    satir: int


@dataclass
class Eksi:
    """Başa gelen eksi: -5, -(2 + 3)"""

    ifade: object
    satir: int


@dataclass
class Degil:
    """degil x > 3"""

    ifade: object
    satir: int


@dataclass
class IkiliIslem:
    """İki değer arasında işlem ya da karşılaştırma: sol + sag, sol < sag ..."""

    sol: object
    isaret: str
    sag: object
    satir: int


@dataclass
class MantikIslem:
    """sol ve sag, sol veya sag"""

    sol: object
    isaret: str  # "ve" ya da "veya"
    sag: object
    satir: int


@dataclass
class Sor:
    """sor "Adın ne?" : kullanıcıdan cevap alır"""

    soru: object  # ifade ya da None
    satir: int


@dataclass
class Cagri:
    """Bir fonksiyonu çalıştırmak: cagir topla(3, 4) ya da rastgele(1, 10)"""

    ad: str
    argumanlar: list
    cagir_ile: bool  # başında cagir var mı
    satir: int


# ---------- komutlar (satırlar) ----------


@dataclass
class YazKomutu:
    ifade: object
    satir: int


@dataclass
class Atama:
    """yas = 15"""

    ad: str
    ifade: object
    satir: int


@dataclass
class EgerKomutu:
    kosul: object
    govde: list
    degilse: object  # komut listesi ya da None
    satir: int


@dataclass
class TekrarlaKomutu:
    sayi: object
    govde: list
    satir: int


@dataclass
class SureceKomutu:
    kosul: object
    govde: list
    satir: int


@dataclass
class FonksiyonTanimi:
    ad: str
    parametreler: list
    govde: list
    satir: int


@dataclass
class DondurKomutu:
    ifade: object  # ifade ya da None
    satir: int


@dataclass
class CagriKomutu:
    """Sonucu kullanılmayan çağrı: cagir selamla("Ali")"""

    cagri: Cagri
    satir: int


@dataclass
class Program:
    komutlar: list
