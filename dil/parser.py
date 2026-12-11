"""Parser: jeton listesini okur ve kodun ağacını kurar.

Komutlar:
  yaz ifade                     x = ifade
  eger kosul { } degilse { }    tekrarla sayi { }      surece kosul { }
  fonksiyon ad(a, b) { }        dondur ifade           cagir ad(...)

İşlem sırası, fonksiyonların birbirini çağırma sırasından gelir:
  veya → ve → degil → karşılaştırma (== < ...) → + - → * / % → başa eksi → asil
  (en sondaki en önce yapılır)
"""

from dil.agac import (
    Atama, Cagri, CagriKomutu, Degil, Degisken, DondurKomutu, EgerKomutu, Eksi,
    FonksiyonTanimi, IkiliIslem, MantikIslem, Mantiksal, Program, Sayi, Sor,
    SureceKomutu, TekrarlaKomutu, YazKomutu, Yazi,
)
from dil.hata import MorpikHatasi
from dil.oneriler import KOMUT_KELIMELERI, oneri

KARSILASTIRMALAR = ("==", "!=", "<", ">", "<=", ">=")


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
        self.blok_derinligi = 0  # kaç { içindeyiz
        self.fonksiyon_icinde = False

    # ---------- küçük yardımcılar ----------

    def bak(self, ileri=0):
        return self.jetonlar[min(self.konum + ileri, len(self.jetonlar) - 1)]

    def ilerle(self):
        jeton = self.bak()
        self.konum += 1
        return jeton

    def uyuyor(self, tur, deger=None, ileri=0):
        jeton = self.bak(ileri)
        return jeton.tur == tur and (deger is None or jeton.deger == deger)

    def isaret_mi(self, deger, ileri=0):
        return self.uyuyor("ISARET", deger, ileri)

    def anahtar_mi(self, deger):
        return self.uyuyor("ANAHTAR", deger)

    def satir_bitti_mi(self):
        return self.uyuyor("SATIR_SONU") or self.uyuyor("SON")

    def komut_bitti_mi(self):
        return self.satir_bitti_mi() or self.isaret_mi("}")

    def bos_satirlari_atla(self):
        while self.uyuyor("SATIR_SONU"):
            self.ilerle()

    # ---------- komut listeleri ve bloklar ----------

    def program(self):
        return Program(self.komut_listesi(acilis=None))

    def komut_listesi(self, acilis):
        """Komutları sırayla okur. acilis: bloğu açan { jetonu; en dışta None."""
        komutlar = []
        while True:
            if self.uyuyor("SATIR_SONU"):
                self.ilerle()
                continue
            if self.uyuyor("SON"):
                if acilis:
                    raise MorpikHatasi(acilis.satir, "Bu satırda açılan { kapanmamış; bloğun sonuna } ekle.")
                return komutlar
            if self.isaret_mi("}"):
                if acilis:
                    return komutlar
                raise MorpikHatasi(self.bak().satir, "Fazladan } var; bunu açan { yok.")
            komutlar.append(self.komut())
            if not self.komut_bitti_mi():
                self.fazladan_hatasi()

    def fazladan_hatasi(self):
        fazla = self.bak()
        onceki = self.jetonlar[self.konum - 1]
        if fazla.deger == "," and onceki.tur == "SAYI" and self.uyuyor("SAYI", ileri=1):
            raise MorpikHatasi(fazla.satir, "Ondalık sayılarda virgül değil nokta kullanılır: 3.5")
        mesaj = f"'{_jeton_metni(fazla)}' fazladan gelmiş; bir satıra tek komut yazılır."
        if fazla.tur in ("SAYI", "YAZI", "KELIME") or fazla.deger == ",":
            mesaj += " Birden çok şeyi yan yana yazdırmak için araya + koy."
        raise MorpikHatasi(fazla.satir, mesaj)

    def blok(self, sahibi, nereden):
        """{ ... } bloğunu okur. { bir alt satırda da olabilir."""
        kayit = self.konum
        self.bos_satirlari_atla()
        if not self.isaret_mi("{"):
            self.konum = kayit
            raise MorpikHatasi(sahibi.satir, f"{nereden} sonra {{ gelmeli.")
        acilis = self.ilerle()
        self.blok_derinligi += 1
        komutlar = self.komut_listesi(acilis)
        self.blok_derinligi -= 1
        self.ilerle()  # kapanan }
        return komutlar

    # ---------- komutlar ----------

    def komut(self):
        jeton = self.bak()

        if jeton.tur == "ANAHTAR":
            if self.isaret_mi("=", ileri=1):
                raise MorpikHatasi(
                    jeton.satir, f"'{jeton.deger}' Morpik'in kendi kelimesi; değişken adı olarak kullanılamaz."
                )
            komutlar = {
                "yaz": self.yaz_komutu,
                "eger": self.eger_komutu,
                "tekrarla": self.tekrarla_komutu,
                "surece": self.surece_komutu,
                "fonksiyon": self.fonksiyon_tanimi,
                "dondur": self.dondur_komutu,
                "cagir": lambda: CagriKomutu(self.cagir_ifadesi(), jeton.satir),
            }
            if jeton.deger in komutlar:
                return komutlar[jeton.deger]()
            if jeton.deger == "degilse":
                raise MorpikHatasi(jeton.satir, "degilse tek başına kullanılmaz; eger bloğunun } işaretinden sonra gelir.")
            if jeton.deger == "sor":
                raise MorpikHatasi(jeton.satir, 'sor\'un cevabını bir değişkene koy: ad = sor "Adın ne?"')

        if jeton.tur == "KELIME":
            if self.isaret_mi("=", ileri=1):
                return self.atama()
            if self.isaret_mi("(", ileri=1):
                return CagriKomutu(self.cagri(cagir_ile=False), jeton.satir)
            ipucu = oneri(jeton.deger, KOMUT_KELIMELERI)
            if ipucu:
                raise MorpikHatasi(jeton.satir, f"'{jeton.deger}' diye bir komut yok.{ipucu}")
            raise MorpikHatasi(
                jeton.satir,
                f"'{jeton.deger}' tek başına bir komut değil. "
                f"Değer vermek için: {jeton.deger} = 5   Yazdırmak için: yaz {jeton.deger}",
            )

        if jeton.tur in ("SAYI", "YAZI", "ANAHTAR") or jeton.deger in ("(", "-"):
            raise MorpikHatasi(jeton.satir, "Bu satırda komut yok; sonucu görmek için başına yaz koy.")
        raise MorpikHatasi(jeton.satir, f"Satır '{_jeton_metni(jeton)}' ile başlayamaz.")

    def yaz_komutu(self):
        jeton = self.ilerle()
        if self.komut_bitti_mi():
            raise MorpikHatasi(jeton.satir, "yaz komutundan sonra ne yazılacağı eksik.")
        return YazKomutu(self.ifade(), jeton.satir)

    def atama(self):
        ad = self.ilerle()
        self.ilerle()  # =
        if self.komut_bitti_mi():
            raise MorpikHatasi(ad.satir, f"'=' işaretinden sonra bir değer gelmeli: {ad.deger} = 5")
        return Atama(ad.deger, self.ifade(), ad.satir)

    def baslik_ifadesi(self, sahibi, ornek):
        """eger / tekrarla / surece kelimesinden sonra gelen ifade."""
        if self.komut_bitti_mi() or self.isaret_mi("{"):
            raise MorpikHatasi(sahibi.satir, f"{sahibi.deger} kelimesinden sonra bir şey eksik. Örnek: {ornek}")
        return self.ifade()

    def eger_komutu(self):
        jeton = self.ilerle()
        kosul = self.baslik_ifadesi(jeton, "eger x > 3 { ... }")
        govde = self.blok(jeton, "eger koşulundan")
        degilse = None
        kayit = self.konum
        self.bos_satirlari_atla()
        if self.anahtar_mi("degilse"):
            degilse_jetonu = self.ilerle()
            if self.anahtar_mi("eger"):
                degilse = [self.eger_komutu()]
            else:
                degilse = self.blok(degilse_jetonu, "degilse kelimesinden")
        else:
            self.konum = kayit
        return EgerKomutu(kosul, govde, degilse, jeton.satir)

    def tekrarla_komutu(self):
        jeton = self.ilerle()
        sayi = self.baslik_ifadesi(jeton, "tekrarla 3 { ... }")
        govde = self.blok(jeton, "tekrar sayısından")
        return TekrarlaKomutu(sayi, govde, jeton.satir)

    def surece_komutu(self):
        jeton = self.ilerle()
        kosul = self.baslik_ifadesi(jeton, "surece i <= 5 { ... }")
        govde = self.blok(jeton, "surece koşulundan")
        return SureceKomutu(kosul, govde, jeton.satir)

    def fonksiyon_tanimi(self):
        jeton = self.ilerle()
        if self.blok_derinligi > 0:
            raise MorpikHatasi(jeton.satir, "fonksiyon yalnız en dışta tanımlanır; bir bloğun içinde tanımlanamaz.")
        if self.uyuyor("ANAHTAR"):
            raise MorpikHatasi(jeton.satir, f"'{self.bak().deger}' Morpik'in kendi kelimesi; fonksiyon adı olamaz.")
        if not self.uyuyor("KELIME"):
            raise MorpikHatasi(jeton.satir, "fonksiyon kelimesinden sonra bir ad gelmeli: fonksiyon topla(a, b) { ... }")
        ad = self.ilerle().deger
        parametreler = self.parametre_listesi(ad, jeton.satir)
        self.fonksiyon_icinde = True
        govde = self.blok(jeton, "fonksiyon parantezinden")
        self.fonksiyon_icinde = False
        return FonksiyonTanimi(ad, parametreler, govde, jeton.satir)

    def parametre_listesi(self, ad, satir):
        if not self.isaret_mi("("):
            raise MorpikHatasi(satir, f"Fonksiyon adından sonra parantez gelmeli: fonksiyon {ad}(a, b)")
        self.ilerle()
        parametreler = []
        if self.isaret_mi(")"):
            self.ilerle()
            return parametreler
        while True:
            if not self.uyuyor("KELIME"):
                raise MorpikHatasi(satir, "Fonksiyonun parantezine yalnız değişken adları yazılır: fonksiyon topla(a, b)")
            parametre = self.ilerle().deger
            if parametre in parametreler:
                raise MorpikHatasi(satir, f"'{parametre}' parantezde iki kez yazılmış.")
            parametreler.append(parametre)
            if self.isaret_mi(","):
                self.ilerle()
            elif self.isaret_mi(")"):
                self.ilerle()
                return parametreler
            else:
                raise MorpikHatasi(satir, "Adların arasına virgül koy ya da parantezi ) ile kapat.")

    def dondur_komutu(self):
        jeton = self.ilerle()
        if not self.fonksiyon_icinde:
            raise MorpikHatasi(jeton.satir, "dondur yalnız bir fonksiyonun içinde kullanılır.")
        if self.komut_bitti_mi():
            return DondurKomutu(None, jeton.satir)
        return DondurKomutu(self.ifade(), jeton.satir)

    # ---------- fonksiyon çağrıları ----------

    def cagir_ifadesi(self):
        jeton = self.ilerle()  # cagir
        if not self.uyuyor("KELIME"):
            raise MorpikHatasi(jeton.satir, "cagir kelimesinden sonra fonksiyon adı gelmeli: cagir topla(3, 4)")
        if not self.isaret_mi("(", ileri=1):
            ad = self.bak().deger
            raise MorpikHatasi(jeton.satir, f"Fonksiyon adından sonra parantez gelmeli: cagir {ad}()")
        return self.cagri(cagir_ile=True)

    def cagri(self, cagir_ile):
        ad = self.ilerle()
        self.ilerle()  # (
        argumanlar = []
        if self.isaret_mi(")"):
            self.ilerle()
            return Cagri(ad.deger, argumanlar, cagir_ile, ad.satir)
        while True:
            argumanlar.append(self.ifade())
            if self.isaret_mi(","):
                self.ilerle()
            elif self.isaret_mi(")"):
                self.ilerle()
                return Cagri(ad.deger, argumanlar, cagir_ile, ad.satir)
            else:
                raise MorpikHatasi(ad.satir, "Değerlerin arasına virgül koy ya da parantezi ) ile kapat.")

    # ---------- ifadeler (değer üreten parçalar) ----------

    def ifade(self):
        return self.veya()

    def veya(self):
        sol = self.ve()
        while self.anahtar_mi("veya"):
            jeton = self.ilerle()
            sol = MantikIslem(sol, "veya", self.ve(), jeton.satir)
        return sol

    def ve(self):
        sol = self.degil()
        while self.anahtar_mi("ve"):
            jeton = self.ilerle()
            sol = MantikIslem(sol, "ve", self.degil(), jeton.satir)
        return sol

    def degil(self):
        if self.anahtar_mi("degil"):
            jeton = self.ilerle()
            return Degil(self.degil(), jeton.satir)
        return self.karsilastirma()

    def karsilastirma(self):
        sol = self.toplama()
        if self.isaret_mi("="):
            raise MorpikHatasi(self.bak().satir, "Karşılaştırmak için == yaz; tek = değer vermek içindir.")
        if self.uyuyor("ISARET") and self.bak().deger in KARSILASTIRMALAR:
            jeton = self.ilerle()
            sol = IkiliIslem(sol, jeton.deger, self.toplama(), jeton.satir)
            if self.uyuyor("ISARET") and self.bak().deger in KARSILASTIRMALAR:
                raise MorpikHatasi(
                    jeton.satir, "İki karşılaştırma yan yana olmaz; 1 < x < 5 yerine 1 < x ve x < 5 yaz."
                )
        return sol

    def toplama(self):
        sol = self.terim()
        while self.isaret_mi("+") or self.isaret_mi("-"):
            isaret = self.ilerle()
            sol = IkiliIslem(sol, isaret.deger, self.terim(), isaret.satir)
        return sol

    def terim(self):
        sol = self.birli()
        while self.isaret_mi("*") or self.isaret_mi("/") or self.isaret_mi("%"):
            isaret = self.ilerle()
            sol = IkiliIslem(sol, isaret.deger, self.birli(), isaret.satir)
        return sol

    def birli(self):
        if self.isaret_mi("-"):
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
        if self.anahtar_mi("dogru") or self.anahtar_mi("yanlis"):
            self.ilerle()
            return Mantiksal(jeton.deger == "dogru", jeton.satir)
        if self.anahtar_mi("sor"):
            self.ilerle()
            if self.komut_bitti_mi() or self.isaret_mi("{"):
                return Sor(None, jeton.satir)
            return Sor(self.toplama(), jeton.satir)
        if self.anahtar_mi("cagir"):
            return self.cagir_ifadesi()
        if jeton.tur == "KELIME":
            if self.isaret_mi("(", ileri=1):
                return self.cagri(cagir_ile=False)
            self.ilerle()
            return Degisken(jeton.deger, jeton.satir)
        if self.isaret_mi("("):
            self.ilerle()
            ic = self.ifade()
            if not self.isaret_mi(")"):
                raise MorpikHatasi(jeton.satir, "Kapanan parantez ) eksik.")
            self.ilerle()
            return ic
        if self.satir_bitti_mi():
            raise MorpikHatasi(jeton.satir, "İşlemin devamı eksik.")
        if jeton.tur == "ANAHTAR":
            raise MorpikHatasi(jeton.satir, f"'{jeton.deger}' bir işlemin içinde kullanılamaz.")
        raise MorpikHatasi(jeton.satir, f"Burada '{_jeton_metni(jeton)}' beklemiyordum.")
