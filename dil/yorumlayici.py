"""Yorumlayıcı: parser'ın kurduğu ağacı gezer ve her düğümü çalıştırır.

Ekranı bilmez: yazılacak her satırı kendisine verilen `yaz` fonksiyonuna gönderir,
soruları da kendisine verilen `sor` fonksiyonuna sorar.
"""

import math

from dil import ayarlar
from dil.agac import (
    Atama, Cagri, CagriKomutu, Degil, Degisken, DondurKomutu, EgerKomutu, Eksi,
    FonksiyonTanimi, IkiliIslem, MantikIslem, Mantiksal, Sayi, Sor, SureceKomutu,
    TekrarlaKomutu, YazKomutu, Yazi,
)
from dil.degerler import cevabi_coz, gosterim, metne_cevir, sayi_mi, tam_sayi_mi, tur_adi
from dil.hata import MorpikHatasi
from dil.hazir import HAZIR_KOMUTLAR
from dil.oneriler import oneri


class _Donus(Exception):
    """dondur komutu fonksiyondan çıkmak için bunu fırlatır; fonksiyon çağrısı yakalar."""

    def __init__(self, deger):
        self.deger = deger


_EN_BUYUK = 10**ayarlar.BASAMAK_SINIRI


def _buyuklugu_denetle(sonuc, satir):
    """Sayı çok büyüdüyse durdurur: dev tam sayılar sayfayı dondurur, ondalıklar 'inf' olur."""
    if isinstance(sonuc, float) and not math.isfinite(sonuc):
        raise MorpikHatasi(satir, "Sayı çok büyüdü; Morpik bu kadar büyük sayılarla çalışamaz.")
    if tam_sayi_mi(sonuc) and abs(sonuc) >= _EN_BUYUK:
        raise MorpikHatasi(satir, f"Sayı çok büyüdü ({ayarlar.BASAMAK_SINIRI} basamaktan uzun).")
    return sonuc


def islem_yap(isaret, sol, sag, satir):
    """İki değer arasında işlem (+ - * / %) ya da karşılaştırma (== != < > <= >=) yapar."""
    return _buyuklugu_denetle(_islem(isaret, sol, sag, satir), satir)


def _islem(isaret, sol, sag, satir):
    if isaret == "==":
        return tur_adi(sol) == tur_adi(sag) and sol == sag
    if isaret == "!=":
        return not (tur_adi(sol) == tur_adi(sag) and sol == sag)

    if isaret in ("<", ">", "<=", ">="):
        if tur_adi(sol) != tur_adi(sag) or isinstance(sol, bool):
            raise MorpikHatasi(
                satir, f"{tur_adi(sol).capitalize()} ile {tur_adi(sag)} '{isaret}' ile karşılaştırılamaz."
            )
        return {"<": sol < sag, ">": sol > sag, "<=": sol <= sag, ">=": sol >= sag}[isaret]

    if isaret == "+" and (isinstance(sol, str) or isinstance(sag, str)):
        return metne_cevir(sol) + metne_cevir(sag)  # yazı birleştirme

    if not (sayi_mi(sol) and sayi_mi(sag)):
        if isinstance(sol, str) or isinstance(sag, str):
            raise MorpikHatasi(satir, f"Yazılarla '{isaret}' yapılamaz; yazılarda yalnız + ile birleştirme var.")
        raise MorpikHatasi(satir, f"Doğru/yanlış değerlerle '{isaret}' yapılamaz.")

    if isaret == "+":
        return sol + sag
    if isaret == "-":
        return sol - sag
    if isaret == "*":
        return sol * sag
    if isaret == "/":
        if sag == 0:
            raise MorpikHatasi(satir, "Sıfıra bölünemez.")
        if tam_sayi_mi(sol) and tam_sayi_mi(sag) and sol % sag == 0:
            return sol // sag  # tam bölünüyorsa tam sayı kalsın: 6 / 2 → 3
        return sol / sag
    if isaret == "%":
        if sag == 0:
            raise MorpikHatasi(satir, "Sıfıra bölümden kalan bulunamaz.")
        return sol % sag
    raise MorpikHatasi(satir, f"'{isaret}' işlemini bilmiyorum.")


class Yorumlayici:
    def __init__(self, yaz=print, sor=input):
        self.yaz = yaz
        self.sor = sor
        self.genel = {}  # en dıştaki değişkenler
        self.yereller = []  # çalışan her fonksiyon çağrısının kendi değişken kutusu
        self.fonksiyonlar = {}
        self.adim = 0

    def kutu(self):
        """Şu an değer verilen değişkenlerin kutusu: fonksiyon içindeysek onun kutusu."""
        return self.yereller[-1] if self.yereller else self.genel

    def calistir(self, program):
        # Önce bütün fonksiyonları tanı; böylece tanımdan önce de çağrılabilirler.
        for komut in program.komutlar:
            if isinstance(komut, FonksiyonTanimi):
                self.fonksiyon_kaydet(komut)
        self.blok_calistir(program.komutlar)

    def fonksiyon_kaydet(self, tanim):
        if tanim.ad in self.fonksiyonlar:
            raise MorpikHatasi(tanim.satir, f"'{tanim.ad}' adında iki fonksiyon var; birinin adını değiştir.")
        if tanim.ad in HAZIR_KOMUTLAR:
            raise MorpikHatasi(tanim.satir, f"'{tanim.ad}' Morpik'in hazır komutu; fonksiyonuna başka ad ver.")
        self.fonksiyonlar[tanim.ad] = tanim

    def adim_say(self, satir):
        self.adim += 1
        if self.adim > ayarlar.ADIM_SINIRI:
            raise MorpikHatasi(
                satir,
                f"Program çok uzun sürdü ({ayarlar.ADIM_SINIRI} adımı geçti) ve durduruldu. "
                "Sonsuz döngü olabilir ya da döngü çok fazla dönüyor.",
            )

    # ---------- komutlar ----------

    def blok_calistir(self, komutlar):
        for komut in komutlar:
            self.komut_calistir(komut)

    def komut_calistir(self, komut):
        self.adim_say(komut.satir)

        if isinstance(komut, YazKomutu):
            self.yaz(metne_cevir(self.hesapla(komut.ifade)))

        elif isinstance(komut, Atama):
            self.kutu()[komut.ad] = self.hesapla(komut.ifade)

        elif isinstance(komut, EgerKomutu):
            if self.kosul_degeri(komut.kosul, "eger"):
                self.blok_calistir(komut.govde)
            elif komut.degilse is not None:
                self.blok_calistir(komut.degilse)

        elif isinstance(komut, TekrarlaKomutu):
            sayi = self.hesapla(komut.sayi)
            if not tam_sayi_mi(sayi) or sayi < 0:
                raise MorpikHatasi(
                    komut.satir, f"tekrarla'dan sonra 0 ya da daha büyük bir tam sayı gelmeli; {gosterim(sayi)} olmaz."
                )
            for _ in range(sayi):
                self.adim_say(komut.satir)
                self.blok_calistir(komut.govde)

        elif isinstance(komut, SureceKomutu):
            while self.kosul_degeri(komut.kosul, "surece"):
                self.adim_say(komut.satir)
                self.blok_calistir(komut.govde)

        elif isinstance(komut, FonksiyonTanimi):
            pass  # program başlarken kaydedildi

        elif isinstance(komut, DondurKomutu):
            raise _Donus(None if komut.ifade is None else self.hesapla(komut.ifade))

        elif isinstance(komut, CagriKomutu):
            self.cagri_yap(komut.cagri)

        else:
            raise MorpikHatasi(komut.satir, "Bu komutu çalıştırmayı bilmiyorum.")

    def kosul_degeri(self, ifade, kelime):
        """Koşulu hesaplar; doğru ya da yanlış çıkmazsa anlaşılır bir hata verir."""
        deger = self.hesapla(ifade)
        if not isinstance(deger, bool):
            raise MorpikHatasi(
                ifade.satir,
                f"{kelime} doğru ya da yanlış bekliyor, ama {gosterim(deger)} geldi. Örnek: {kelime} x > 3",
            )
        return deger

    # ---------- ifadeler ----------

    def hesapla(self, dugum):
        """Bir ifadenin değerini bulur."""
        if isinstance(dugum, (Sayi, Yazi, Mantiksal)):
            return dugum.deger

        if isinstance(dugum, Degisken):
            return self.degisken_oku(dugum)

        if isinstance(dugum, Eksi):
            deger = self.hesapla(dugum.ifade)
            if not sayi_mi(deger):
                raise MorpikHatasi(dugum.satir, f"Eksi yalnız sayıların başına konur; {gosterim(deger)} sayı değil.")
            return -deger

        if isinstance(dugum, Degil):
            return not self.kosul_degeri(dugum.ifade, "degil")

        if isinstance(dugum, MantikIslem):
            sol = self.kosul_degeri(dugum.sol, dugum.isaret)
            # Sonuç belliyse sağ tarafa hiç bakma: yanlış ve ... = yanlış, doğru veya ... = doğru
            if dugum.isaret == "ve" and not sol:
                return False
            if dugum.isaret == "veya" and sol:
                return True
            return self.kosul_degeri(dugum.sag, dugum.isaret)

        if isinstance(dugum, IkiliIslem):
            sol = self.hesapla(dugum.sol)
            sag = self.hesapla(dugum.sag)
            return islem_yap(dugum.isaret, sol, sag, dugum.satir)

        if isinstance(dugum, Sor):
            soru = "" if dugum.soru is None else metne_cevir(self.hesapla(dugum.soru))
            cevap = self.sor(soru)
            if cevap is None:  # soru penceresinde İptal'e basıldı
                raise MorpikHatasi(dugum.satir, "Soru iptal edildi; program durduruldu.")
            return cevabi_coz(cevap)

        if isinstance(dugum, Cagri):
            deger = self.cagri_yap(dugum)
            if deger is None:
                raise MorpikHatasi(
                    dugum.satir, f"'{dugum.ad}' bir değer döndürmedi; fonksiyonda dondur unutulmuş olabilir."
                )
            return deger

        raise MorpikHatasi(dugum.satir, "Bu ifadeyi hesaplamayı bilmiyorum.")

    def degisken_oku(self, dugum):
        kutu = self.kutu()
        if dugum.ad in kutu:
            return kutu[dugum.ad]
        if dugum.ad in self.genel:
            return self.genel[dugum.ad]
        bilinenler = list(kutu) + list(self.genel) + ["dogru", "yanlis"]
        ipucu = oneri(dugum.ad, bilinenler) or f" Önce değer ver: {dugum.ad} = 5"
        raise MorpikHatasi(dugum.satir, f"'{dugum.ad}' diye bir değişken yok.{ipucu}")

    # ---------- fonksiyonlar ----------

    def cagri_yap(self, cagri):
        degerler = [self.hesapla(arguman) for arguman in cagri.argumanlar]

        if cagri.ad in self.fonksiyonlar:
            if not cagri.cagir_ile:
                raise MorpikHatasi(cagri.satir, f"Kendi fonksiyonların cagir ile çalıştırılır: cagir {cagri.ad}(...)")
            return self.fonksiyon_calistir(self.fonksiyonlar[cagri.ad], degerler, cagri.satir)

        if cagri.ad in HAZIR_KOMUTLAR:
            return HAZIR_KOMUTLAR[cagri.ad](degerler, cagri.satir)

        bilinenler = list(self.fonksiyonlar) + list(HAZIR_KOMUTLAR)
        ipucu = oneri(cagri.ad, bilinenler)
        raise MorpikHatasi(cagri.satir, f"'{cagri.ad}' diye bir fonksiyon yok.{ipucu}")

    def fonksiyon_calistir(self, tanim, degerler, satir):
        if len(degerler) != len(tanim.parametreler):
            raise MorpikHatasi(
                satir, f"'{tanim.ad}' {len(tanim.parametreler)} değer bekliyor, {len(degerler)} verildi."
            )
        if len(self.yereller) >= ayarlar.CAGRI_SINIRI:
            raise MorpikHatasi(
                satir,
                f"Fonksiyonlar iç içe çok fazla çağrıldı ({ayarlar.CAGRI_SINIRI} kat). "
                "Bir fonksiyon kendini durmadan çağırıyor olabilir.",
            )
        self.yereller.append(dict(zip(tanim.parametreler, degerler)))
        try:
            self.blok_calistir(tanim.govde)
        except _Donus as donus:
            return donus.deger
        finally:
            self.yereller.pop()
        return None
