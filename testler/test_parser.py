import unittest

from dil.agac import (
    Atama, Cagri, CagriKomutu, EgerKomutu, Eksi, FonksiyonTanimi, IkiliIslem, MantikIslem, Sayi,
    SureceKomutu, TekrarlaKomutu, YazKomutu,
)
from dil.hata import MorpikHatasi
from dil.lexer import parcala
from dil.parser import agac_kur


def kur(kod):
    return agac_kur(parcala(kod))


class IslemTesti(unittest.TestCase):
    def test_carpma_once_yapilir(self):
        komut = kur("yaz 2 + 3 * 4").komutlar[0]
        self.assertIsInstance(komut, YazKomutu)
        toplama = komut.ifade
        self.assertEqual(toplama.isaret, "+")
        self.assertEqual(toplama.sag.isaret, "*")

    def test_parantez_once_yapilir(self):
        carpma = kur("yaz (2 + 3) * 4").komutlar[0].ifade
        self.assertEqual(carpma.isaret, "*")
        self.assertIsInstance(carpma.sol, IkiliIslem)
        self.assertEqual(carpma.sol.isaret, "+")

    def test_soldan_saga(self):
        # 10 - 3 - 2  →  (10 - 3) - 2
        cikarma = kur("yaz 10 - 3 - 2").komutlar[0].ifade
        self.assertIsInstance(cikarma.sol, IkiliIslem)
        self.assertEqual(cikarma.sag, Sayi(2, 1))

    def test_bas_eksi(self):
        self.assertIsInstance(kur("yaz -5").komutlar[0].ifade, Eksi)

    def test_karsilastirma_toplamadan_sonra(self):
        # x + 1 > 3  →  (x + 1) > 3
        ifade = kur("yaz x + 1 > 3").komutlar[0].ifade
        self.assertEqual(ifade.isaret, ">")
        self.assertEqual(ifade.sol.isaret, "+")

    def test_ve_veyadan_once(self):
        # a veya b ve c  →  a veya (b ve c)
        ifade = kur("yaz a veya b ve c").komutlar[0].ifade
        self.assertEqual(ifade.isaret, "veya")
        self.assertIsInstance(ifade.sag, MantikIslem)
        self.assertEqual(ifade.sag.isaret, "ve")


class KomutTesti(unittest.TestCase):
    def test_bos_satirlar_atlanir(self):
        self.assertEqual(len(kur("\n\nyaz 1\n\n\nyaz 2\n").komutlar), 2)

    def test_atama(self):
        komut = kur("yas = 15").komutlar[0]
        self.assertIsInstance(komut, Atama)
        self.assertEqual(komut.ad, "yas")

    def test_eger_degilse(self):
        kod = 'eger x > 3 {\n  yaz "büyük"\n} degilse {\n  yaz "küçük"\n}'
        komut = kur(kod).komutlar[0]
        self.assertIsInstance(komut, EgerKomutu)
        self.assertEqual(len(komut.govde), 1)
        self.assertEqual(len(komut.degilse), 1)

    def test_degilse_alt_satirda(self):
        komut = kur("eger x > 3 {\n yaz 1\n}\ndegilse {\n yaz 2\n}").komutlar[0]
        self.assertIsNotNone(komut.degilse)

    def test_degilse_eger_zinciri(self):
        komut = kur("eger x > 3 { yaz 1 } degilse eger x > 1 { yaz 2 } degilse { yaz 3 }").komutlar[0]
        ic = komut.degilse[0]
        self.assertIsInstance(ic, EgerKomutu)
        self.assertIsNotNone(ic.degilse)

    def test_tek_satirlik_blok(self):
        komut = kur('tekrarla 3 { yaz "Selam" }').komutlar[0]
        self.assertIsInstance(komut, TekrarlaKomutu)
        self.assertEqual(len(komut.govde), 1)

    def test_surece(self):
        self.assertIsInstance(kur("surece i <= 5 {\n i = i + 1\n}").komutlar[0], SureceKomutu)

    def test_fonksiyon(self):
        tanim = kur("fonksiyon topla(a, b) {\n dondur a + b\n}").komutlar[0]
        self.assertIsInstance(tanim, FonksiyonTanimi)
        self.assertEqual(tanim.parametreler, ["a", "b"])

    def test_cagri(self):
        atama = kur("sonuc = cagir topla(3, 4)").komutlar[0]
        self.assertIsInstance(atama.ifade, Cagri)
        self.assertTrue(atama.ifade.cagir_ile)
        self.assertEqual(len(atama.ifade.argumanlar), 2)
        self.assertIsInstance(kur('cagir selamla("Ali")').komutlar[0], CagriKomutu)

    def test_hazir_komut_cagir_istemez(self):
        cagri = kur("gizli = rastgele(1, 10)").komutlar[0].ifade
        self.assertFalse(cagri.cagir_ile)


class ParserHataTesti(unittest.TestCase):
    def test_hatalar_dogru_satirda(self):
        hatali_kodlar = {
            "yaz (2 + 3": 1,  # parantez kapanmamış
            "yaz": 1,  # ne yazılacağı yok
            "yaz 1 +": 1,  # işlemin devamı yok
            "yaz 1\n3 + 4": 2,  # yaz unutulmuş
            "yaz 1 2": 1,  # fazladan şey
            "selam": 1,  # bilinmeyen komut
            "eger x > 3 {\n yaz 1\n": 1,  # { kapanmamış: açıldığı satır
            "yaz 1\n}": 2,  # fazladan }
            "eger x > 3\n yaz 1": 1,  # { yok
            "eger {\n}": 1,  # koşul yok
            "eger x = 3 { }": 1,  # == yerine =
            "dondur 5": 1,  # fonksiyon dışında dondur
            "eger dogru {\n fonksiyon f() { }\n}": 2,  # blok içinde fonksiyon
            "degilse { }": 1,  # tek başına degilse
            "yaz = 5": 1,  # anahtar kelime değişken olamaz
            "cagir topla": 1,  # parantez yok
            "yaz 1 < x < 5": 1,  # iki karşılaştırma
        }
        for kod, satir in hatali_kodlar.items():
            with self.subTest(kod=kod):
                with self.assertRaises(MorpikHatasi) as h:
                    kur(kod)
                self.assertEqual(h.exception.satir, satir)


if __name__ == "__main__":
    unittest.main()
