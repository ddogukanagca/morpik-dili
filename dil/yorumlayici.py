"""Yorumlayıcı: parser'ın kurduğu ağacı gezer ve her düğümü çalıştırır.

Ekranı bilmez: yazılacak her satırı kendisine verilen `yaz` fonksiyonuna gönderir.
"""

from dil.agac import Eksi, IkiliIslem, Sayi, YazKomutu, Yazi
from dil.hata import MorpikHatasi


def metne_cevir(deger):
    """Bir değeri ekranda görünecek hâline çevirir: 3.0 → "3", 0.1 + 0.2 → "0.3"."""
    if isinstance(deger, str):
        return deger
    if isinstance(deger, float):
        if deger.is_integer():
            return str(int(deger))
        return repr(round(deger, 10))
    return str(deger)


def _sayi_mi(deger):
    return isinstance(deger, (int, float))


def islem_yap(isaret, sol, sag, satir):
    """İki değer arasında + - * / % işlemini yapar."""
    if isaret == "+" and (isinstance(sol, str) or isinstance(sag, str)):
        return metne_cevir(sol) + metne_cevir(sag)  # yazı birleştirme

    if not (_sayi_mi(sol) and _sayi_mi(sag)):
        raise MorpikHatasi(satir, f"Yazılarla '{isaret}' yapılamaz; yazılarda yalnız + ile birleştirme var.")

    if isaret == "+":
        return sol + sag
    if isaret == "-":
        return sol - sag
    if isaret == "*":
        return sol * sag
    if isaret == "/":
        if sag == 0:
            raise MorpikHatasi(satir, "Sıfıra bölünemez.")
        if isinstance(sol, int) and isinstance(sag, int) and sol % sag == 0:
            return sol // sag  # tam bölünüyorsa tam sayı kalsın: 6 / 2 → 3
        return sol / sag
    if isaret == "%":
        if sag == 0:
            raise MorpikHatasi(satir, "Sıfıra bölümden kalan bulunamaz.")
        return sol % sag
    raise MorpikHatasi(satir, f"'{isaret}' işlemini bilmiyorum.")


class Yorumlayici:
    def __init__(self, yaz=print):
        self.yaz = yaz

    def calistir(self, program):
        for komut in program.komutlar:
            self.komut_calistir(komut)

    def komut_calistir(self, komut):
        if isinstance(komut, YazKomutu):
            self.yaz(metne_cevir(self.hesapla(komut.ifade)))
        else:
            raise MorpikHatasi(komut.satir, "Bu komutu çalıştırmayı bilmiyorum.")

    def hesapla(self, dugum):
        """Bir ifadenin değerini bulur."""
        if isinstance(dugum, (Sayi, Yazi)):
            return dugum.deger
        if isinstance(dugum, Eksi):
            deger = self.hesapla(dugum.ifade)
            if not _sayi_mi(deger):
                raise MorpikHatasi(dugum.satir, "Yazının başına eksi konmaz.")
            return -deger
        if isinstance(dugum, IkiliIslem):
            sol = self.hesapla(dugum.sol)
            sag = self.hesapla(dugum.sag)
            return islem_yap(dugum.isaret, sol, sag, dugum.satir)
        raise MorpikHatasi(dugum.satir, "Bu ifadeyi hesaplamayı bilmiyorum.")
