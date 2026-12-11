"""Hata mesajları: doğru satırı gösteriyor ve yol gösteriyor mu?"""

import unittest

from morpik import calistir


def hata(kod):
    sonuc = calistir(kod)
    assert sonuc["hata"] is not None, "hata bekleniyordu"
    return sonuc["hata"]


class OneriTesti(unittest.TestCase):
    def test_yanlis_yazilmis_komut(self):
        self.assertIn("'yaz' mı demek istedin?", hata('yz "selam"')["mesaj"])
        self.assertIn("'tekrarla' mı demek istedin?", hata("tekrala 3 { }")["mesaj"])

    def test_baska_dilden_kelime(self):
        self.assertIn("print yerine yaz", hata('print("selam")')["mesaj"])
        self.assertIn("while yerine surece", hata("while x { }")["mesaj"])
        self.assertIn("True yerine dogru", hata("x = True")["mesaj"])

    def test_yanlis_yazilmis_degisken(self):
        mesaj = hata("sayac = 1\nyaz sayc")["mesaj"]
        self.assertIn("'sayac' mı demek istedin?", mesaj)

    def test_turkce_harf_farki(self):
        self.assertIn("'sayı' mı demek istedin?", hata("sayı = 1\nyaz sayi")["mesaj"])

    def test_yanlis_yazilmis_fonksiyon(self):
        self.assertIn("'rastgele' mı demek istedin?", hata("yaz rastgel(1, 5)")["mesaj"])

    def test_benzeri_yoksa_nasil_yapilacagini_soyler(self):
        self.assertIn("Önce değer ver: zzz = 5", hata("yaz zzz")["mesaj"])


class SatirTesti(unittest.TestCase):
    def test_fonksiyon_icindeki_hata_kendi_satirinda(self):
        kod = "fonksiyon bol(a) {\n    dondur 10 / a\n}\nyaz cagir bol(0)"
        self.assertEqual(hata(kod)["satir"], 2)

    def test_dongu_icindeki_hata_kendi_satirinda(self):
        kod = "i = 3\nsurece i > -1 {\n    yaz 6 / i\n    i = i - 1\n}"
        sonuc = calistir(kod)
        self.assertEqual(sonuc["cikti"], ["2", "3", "6"])
        self.assertEqual(sonuc["hata"]["satir"], 3)

    def test_tek_esittir_ipucu(self):
        self.assertIn("==", hata("x = 1\neger x = 1 { }")["mesaj"])

    def test_yan_yana_iki_deger(self):
        self.assertIn("araya + koy", hata('yaz "Yaş: " 15')["mesaj"])

    def test_ondalikta_virgul(self):
        self.assertIn("nokta", hata("x = 3,5")["mesaj"])

    def test_noktayla_baslayan_ondalik(self):
        self.assertIn("0.5", hata("yaz .5")["mesaj"])

    def test_rakamla_baslayan_ad(self):
        self.assertIn("rakamla başlayamaz", hata("2x = 5")["mesaj"])

    def test_beklenmedik_python_hatasi_da_duzgun_doner(self):
        sonuc = calistir('x = sor "?"', sor=lambda soru: 1 / 0)
        self.assertIsNone(sonuc["hata"]["satir"])
        self.assertIn("beklenmedik", sonuc["hata"]["mesaj"])


if __name__ == "__main__":
    unittest.main()
