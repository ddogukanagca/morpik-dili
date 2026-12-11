import unittest

from dil.degerler import cevabi_coz
from morpik import calistir


def cikti(kod, cevaplar=()):
    """Kodu çalıştırır, hata yoksa çıktı satırlarını döndürür. cevaplar: sor'a sırayla verilecekler."""
    kalan = list(cevaplar)
    sonuc = calistir(kod, sor=lambda soru: kalan.pop(0))
    assert sonuc["hata"] is None, sonuc["hata"]
    return sonuc["cikti"]


def hata(kod):
    sonuc = calistir(kod)
    assert sonuc["hata"] is not None, "hata bekleniyordu"
    return sonuc["hata"]


class TemelTesti(unittest.TestCase):
    def test_merhaba(self):
        self.assertEqual(cikti('yaz "Merhaba dünya"'), ["Merhaba dünya"])

    def test_dort_islem(self):
        ornekler = {
            "yaz 2 + 3 * 4": "14",
            "yaz (2 + 3) * 4": "20",
            "yaz 10 - 3 - 2": "5",
            "yaz 6 / 2": "3",
            "yaz 7 / 2": "3.5",
            "yaz 17 % 5": "2",
            "yaz -3 + 10": "7",
            "yaz 0.1 + 0.2": "0.3",
            "yaz 1.5 * 2": "3",
        }
        for kod, beklenen in ornekler.items():
            with self.subTest(kod=kod):
                self.assertEqual(cikti(kod), [beklenen])

    def test_yazi_birlestirme(self):
        self.assertEqual(cikti('yaz "Sonuç: " + 42'), ["Sonuç: 42"])
        self.assertEqual(cikti('yaz "a" + "b"'), ["ab"])

    def test_birden_cok_satir(self):
        self.assertEqual(cikti("yaz 1\n# not\nyaz 2"), ["1", "2"])

    def test_sifira_bolme(self):
        sonuc = calistir("yaz 1\nyaz 5 / 0\nyaz 3")
        self.assertEqual(sonuc["cikti"], ["1"])  # hatadan önceki çıktı kalır
        self.assertEqual(sonuc["hata"]["satir"], 2)

    def test_yazim_hatasi_hic_calistirmaz(self):
        sonuc = calistir("yaz 1\nyaz 2\nyaz (3")
        self.assertEqual(sonuc["cikti"], [])
        self.assertEqual(sonuc["hata"]["satir"], 3)


class BuyukSayiTesti(unittest.TestCase):
    def test_buyuk_ama_sinirda_sayi_calisir(self):
        kod = "x = 1\ni = 1\nsurece i <= 100 {\n    x = x * i\n    i = i + 1\n}\nyaz x"
        self.assertEqual(len(cikti(kod)[0]), 158)  # 100 faktöriyel 158 basamak

    def test_dev_sayi_durdurulur(self):
        # her turda basamak sayısı ikiye katlanır; durdurulmasa sayfa donardı
        sonuc = hata("x = 10\ntekrarla 30 {\n    x = x * x\n}\nyaz x")
        self.assertEqual(sonuc["satir"], 3)
        self.assertIn("çok büyüdü", sonuc["mesaj"])

    def test_sonsuz_ondalik_durdurulur(self):
        self.assertIn("çok büyüdü", hata("x = 1.5\ntekrarla 400 {\n    x = x * 1000\n}")["mesaj"])


class DegiskenTesti(unittest.TestCase):
    def test_deger_verip_okuma(self):
        self.assertEqual(cikti("yas = 15\nyaz yas + 1"), ["16"])

    def test_degeri_degistirme(self):
        self.assertEqual(cikti("x = 1\nx = x + 1\nx = x * 10\nyaz x"), ["20"])

    def test_turkce_harfli_ad(self):
        self.assertEqual(cikti('ad = "Ayşe"\nyaz "Selam " + ad'), ["Selam Ayşe"])

    def test_olmayan_degisken(self):
        self.assertEqual(hata("yaz yas")["satir"], 1)


class KarsilastirmaTesti(unittest.TestCase):
    def test_karsilastirmalar(self):
        ornekler = {
            "yaz 3 > 2": "doğru",
            "yaz 3 < 2": "yanlış",
            "yaz 3 == 3": "doğru",
            "yaz 3 != 3": "yanlış",
            "yaz 2 <= 2": "doğru",
            "yaz 2 >= 3": "yanlış",
            'yaz "a" == "a"': "doğru",
            'yaz 1 == "1"': "yanlış",
            "yaz 1 == dogru": "yanlış",
            "yaz 1 + 1 == 2": "doğru",
        }
        for kod, beklenen in ornekler.items():
            with self.subTest(kod=kod):
                self.assertEqual(cikti(kod), [beklenen])

    def test_ve_veya_degil(self):
        ornekler = {
            "yaz dogru ve yanlis": "yanlış",
            "yaz dogru veya yanlis": "doğru",
            "yaz degil yanlis": "doğru",
            "yaz degil 3 > 5": "doğru",
            "yaz 1 < 2 ve 2 < 3": "doğru",
            "yaz yanlış veya doğru": "doğru",
        }
        for kod, beklenen in ornekler.items():
            with self.subTest(kod=kod):
                self.assertEqual(cikti(kod), [beklenen])

    def test_ve_gereksizse_sagina_bakmaz(self):
        # sağ taraf hata verirdi ama sol yanlış olduğu için hiç hesaplanmaz
        self.assertEqual(cikti("yaz yanlis ve (1 / 0 == 1)"), ["yanlış"])

    def test_sayi_ile_yazi_buyukluk_karsilastirilmaz(self):
        self.assertIn("karşılaştırılamaz", hata('yaz 3 < "5"')["mesaj"])


class SorVeEgerTesti(unittest.TestCase):
    KOD = """
yas = sor "Kaç yaşındasın?"
eğer yas >= 18 {
    yaz "Yetişkin"
} değilse {
    yaz "Çocuk"
}
"""

    def test_eger_dogru(self):
        self.assertEqual(cikti(self.KOD, ["20"]), ["Yetişkin"])

    def test_eger_yanlis(self):
        self.assertEqual(cikti(self.KOD, ["9"]), ["Çocuk"])

    def test_sor_soruyu_gonderir(self):
        sorulanlar = []
        calistir('ad = sor "Adın ne?"', sor=lambda soru: sorulanlar.append(soru) or "Ali")
        self.assertEqual(sorulanlar, ["Adın ne?"])

    def test_sor_cevabi(self):
        self.assertEqual(cikti('ad = sor "Adın?"\nyaz "Selam " + ad', ["Ali"]), ["Selam Ali"])
        self.assertEqual(cikti('x = sor "Sayı?"\nyaz x * 2', ["3,5"]), ["7"])
        self.assertEqual(cikti('x = sor "Sayı?"\nyaz x + 1', [" 41 "]), ["42"])

    def test_cevap_ne_zaman_sayi_olur(self):
        ornekler = {"18": 18, "-4": -4, "3,5": 3.5, "2.25": 2.25, " 7 ": 7,
                    "Ali": "Ali", "1_000": "1_000", "1e5": "1e5", "nan": "nan", "": "", "٣": "٣"}
        for cevap, beklenen in ornekler.items():
            with self.subTest(cevap=cevap):
                self.assertEqual(cevabi_coz(cevap), beklenen)

    def test_soru_iptal_edilirse_program_durur(self):
        sonuc = calistir('yaz 1\nx = sor "?"\nyaz 2', sor=lambda soru: None)
        self.assertEqual(sonuc["cikti"], ["1"])
        self.assertEqual(sonuc["hata"]["satir"], 2)

    def test_degilse_eger(self):
        kod = """
not_ = sor "Not?"
eger not_ >= 85 { yaz "pekiyi" }
degilse eger not_ >= 50 { yaz "geçti" }
degilse { yaz "kaldı" }
"""
        self.assertEqual(cikti(kod, ["90"]), ["pekiyi"])
        self.assertEqual(cikti(kod, ["60"]), ["geçti"])
        self.assertEqual(cikti(kod, ["10"]), ["kaldı"])

    def test_kosul_dogru_yanlis_olmali(self):
        self.assertIn("doğru ya da yanlış", hata("eger 5 { yaz 1 }")["mesaj"])


class DonguTesti(unittest.TestCase):
    def test_tekrarla(self):
        self.assertEqual(cikti('tekrarla 3 { yaz "Selam" }'), ["Selam"] * 3)

    def test_tekrarla_sifir(self):
        self.assertEqual(cikti("tekrarla 0 { yaz 1 }"), [])

    def test_surece(self):
        kod = "i = 1\nsurece i <= 5 {\n    yaz i\n    i = i + 1\n}"
        self.assertEqual(cikti(kod), ["1", "2", "3", "4", "5"])

    def test_ic_ice_dongu(self):
        kod = "i = 1\ntekrarla 2 {\n  tekrarla 2 {\n    yaz i\n    i = i + 1\n  }\n}"
        self.assertEqual(cikti(kod), ["1", "2", "3", "4"])

    def test_sonsuz_dongu_durdurulur(self):
        sonuc = calistir("yaz 1\ni = 1\nsurece i > 0 {\n    i = i + 1\n}")
        self.assertEqual(sonuc["cikti"], ["1"])
        self.assertIn("Sonsuz döngü", sonuc["hata"]["mesaj"])

    def test_bos_sonsuz_dongu_de_durdurulur(self):
        self.assertIn("Sonsuz döngü", hata("surece dogru { }")["mesaj"])

    def test_tekrarla_yanlis_sayi(self):
        self.assertEqual(hata("tekrarla 2.5 { yaz 1 }")["satir"], 1)
        self.assertEqual(hata('tekrarla "3" { yaz 1 }')["satir"], 1)
        self.assertEqual(hata("tekrarla -1 { yaz 1 }")["satir"], 1)


class FonksiyonTesti(unittest.TestCase):
    def test_dondur(self):
        kod = "fonksiyon topla(a, b) {\n    dondur a + b\n}\nsonuc = cagir topla(3, 4)\nyaz sonuc"
        self.assertEqual(cikti(kod), ["7"])

    def test_cagir_komut_olarak(self):
        kod = 'fonksiyon selamla(ad) {\n    yaz "Selam " + ad\n}\ncagir selamla("Ali")\nçağır selamla("Ayşe")'
        self.assertEqual(cikti(kod), ["Selam Ali", "Selam Ayşe"])

    def test_tanimdan_once_cagrilabilir(self):
        self.assertEqual(cikti("yaz cagir iki()\nfonksiyon iki() { dondur 2 }"), ["2"])

    def test_dondur_fonksiyondan_hemen_cikar(self):
        kod = "fonksiyon f() {\n    dondur 1\n    yaz \"buraya gelmez\"\n}\nyaz cagir f()"
        self.assertEqual(cikti(kod), ["1"])

    def test_donguden_dondur(self):
        kod = """
fonksiyon ilk_buyuk(sinir) {
    i = 1
    surece dogru {
        eger i * i > sinir { dondur i }
        i = i + 1
    }
}
yaz cagir ilk_buyuk(50)
"""
        self.assertEqual(cikti(kod), ["8"])

    def test_kendini_cagiran_fonksiyon(self):
        kod = """
fonksiyon faktoriyel(n) {
    eger n <= 1 { dondur 1 }
    dondur n * cagir faktoriyel(n - 1)
}
yaz cagir faktoriyel(5)
"""
        self.assertEqual(cikti(kod), ["120"])

    def test_fonksiyon_degiskenleri_disariya_karismaz(self):
        kod = "x = 1\nfonksiyon f() {\n    x = 99\n    dondur x\n}\nyaz cagir f()\nyaz x"
        self.assertEqual(cikti(kod), ["99", "1"])

    def test_fonksiyon_disaridakini_okuyabilir(self):
        kod = 'selam = "Merhaba"\nfonksiyon f(ad) { dondur selam + " " + ad }\nyaz cagir f("Ali")'
        self.assertEqual(cikti(kod), ["Merhaba Ali"])

    def test_degersiz_fonksiyon_ifade_icinde(self):
        kod = "fonksiyon f() { yaz 1 }\nx = cagir f()"
        self.assertIn("dondur", hata(kod)["mesaj"])

    def test_yanlis_deger_sayisi(self):
        kod = "fonksiyon topla(a, b) { dondur a + b }\nyaz cagir topla(1)"
        self.assertIn("2 değer bekliyor, 1 verildi", hata(kod)["mesaj"])

    def test_cagir_unutulursa(self):
        kod = "fonksiyon topla(a, b) { dondur a + b }\nyaz topla(1, 2)"
        self.assertIn("cagir topla", hata(kod)["mesaj"])

    def test_sonsuz_cagri_durdurulur(self):
        kod = "fonksiyon f(n) { cagir f(n + 1) }\ncagir f(1)"
        self.assertIn("iç içe", hata(kod)["mesaj"])

    def test_ayni_adla_iki_fonksiyon(self):
        self.assertEqual(hata("fonksiyon f() { }\nfonksiyon f() { }")["satir"], 2)


class RastgeleTesti(unittest.TestCase):
    def test_aralik_icinde(self):
        sonuclar = {int(cikti("yaz rastgele(1, 3)")[0]) for _ in range(200)}
        self.assertEqual(sonuclar, {1, 2, 3})

    def test_yanlis_kullanim(self):
        for kod in ("yaz rastgele(1)", "yaz rastgele(10, 1)", "yaz rastgele(1.5, 3)", 'yaz rastgele("a", 3)'):
            with self.subTest(kod=kod):
                self.assertEqual(hata(kod)["satir"], 1)


if __name__ == "__main__":
    unittest.main()
