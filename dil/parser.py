"""Parser: jeton listesini okur ve kodun ağacını kurar.

İşlem sırası, fonksiyonların birbirini çağırma sırasından gelir:
  ifade  →  + ve -           (en son yapılır)
  terim  →  * / %
  birli  →  başa gelen eksi
  asil   →  sayı, yazı, ( ... )   (en önce yapılır)
"""

from dil.agac import Eksi, IkiliIslem, Program, Sayi, YazKomutu, Yazi
from dil.hata import MorpikHatasi


def agac_kur(jetonlar):
    """Jeton listesinden Program ağacı kurar."""
    return _Parser(jetonlar).program()


def _jeton_metni(jeton):
    """Hata mesajında jetonu kullanıcının yazdığı gibi gösterir."""
    if jeton.tur == "YAZI":
        return f'"{jeton.deger}"'
    if jeton.tur in ("SATIR_SONU", "SON"):
        return "satır sonu"
    return str(jeton.deger)


class _Parser:
    def __init__(self, jetonlar):
        self.jetonlar = jetonlar
        self.konum = 0

    # --- küçük yardımcılar ---

    def bak(self):
        return self.jetonlar[self.konum]

    def ilerle(self):
        jeton = self.bak()
        self.konum += 1
        return jeton

    def uyuyor(self, tur, deger=None):
        jeton = self.bak()
        return jeton.tur == tur and (deger is None or jeton.deger == deger)

    def satir_bitti_mi(self):
        return self.uyuyor("SATIR_SONU") or self.uyuyor("SON")

    # --- kurallar ---

    def program(self):
        komutlar = []
        while not self.uyuyor("SON"):
            if self.uyuyor("SATIR_SONU"):  # boş satır
                self.ilerle()
                continue
            komutlar.append(self.komut())
            if not self.satir_bitti_mi():
                fazla = self.bak()
                raise MorpikHatasi(
                    fazla.satir, f"'{_jeton_metni(fazla)}' fazladan gelmiş; bir satıra tek komut yazılır."
                )
        return Program(komutlar)

    def komut(self):
        jeton = self.bak()
        if self.uyuyor("ANAHTAR", "yaz"):
            self.ilerle()
            if self.satir_bitti_mi():
                raise MorpikHatasi(jeton.satir, "yaz komutundan sonra ne yazılacağı eksik.")
            return YazKomutu(self.ifade(), jeton.satir)
        if jeton.tur in ("SAYI", "YAZI") or jeton.deger in ("(", "-"):
            raise MorpikHatasi(jeton.satir, "Bu satırda komut yok; sonucu görmek için başına yaz koy.")
        raise MorpikHatasi(jeton.satir, f"'{_jeton_metni(jeton)}' diye bir komut bilmiyorum.")

    def ifade(self):
        sol = self.terim()
        while self.uyuyor("ISARET", "+") or self.uyuyor("ISARET", "-"):
            isaret = self.ilerle()
            sag = self.terim()
            sol = IkiliIslem(sol, isaret.deger, sag, isaret.satir)
        return sol

    def terim(self):
        sol = self.birli()
        while self.uyuyor("ISARET", "*") or self.uyuyor("ISARET", "/") or self.uyuyor("ISARET", "%"):
            isaret = self.ilerle()
            sag = self.birli()
            sol = IkiliIslem(sol, isaret.deger, sag, isaret.satir)
        return sol

    def birli(self):
        if self.uyuyor("ISARET", "-"):
            eksi = self.ilerle()
            return Eksi(self.birli(), eksi.satir)
        return self.asil()

    def asil(self):
        jeton = self.bak()
        if jeton.tur == "SAYI":
            self.ilerle()
            return Sayi(jeton.deger, jeton.satir)
        if jeton.tur == "YAZI":
            self.ilerle()
            return Yazi(jeton.deger, jeton.satir)
        if self.uyuyor("ISARET", "("):
            self.ilerle()
            ic = self.ifade()
            if not self.uyuyor("ISARET", ")"):
                raise MorpikHatasi(jeton.satir, "Kapanan parantez ) eksik.")
            self.ilerle()
            return ic
        if self.satir_bitti_mi():
            raise MorpikHatasi(jeton.satir, "İşlemin devamı eksik.")
        if jeton.tur == "KELIME":
            raise MorpikHatasi(jeton.satir, f"'{jeton.deger}' nedir bilmiyorum.")
        raise MorpikHatasi(jeton.satir, f"Burada '{_jeton_metni(jeton)}' beklemiyordum.")
