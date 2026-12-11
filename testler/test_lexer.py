import unittest

from dil.hata import MorpikHatasi
from dil.lexer import parcala


def turler(kod):
    return [j.tur for j in parcala(kod)]


class LexerTesti(unittest.TestCase):
    def test_basit_satir(self):
        jetonlar = parcala("yaz 3 + 4")
        self.assertEqual(
            [(j.tur, j.deger) for j in jetonlar],
            [("ANAHTAR", "yaz"), ("SAYI", 3), ("ISARET", "+"), ("SAYI", 4), ("SON", None)],
        )

    def test_ondalik_sayi(self):
        self.assertEqual(parcala("3.5")[0].deger, 3.5)

    def test_yazi_turkce_harfli(self):
        self.assertEqual(parcala('"Merhaba dünya"')[0].deger, "Merhaba dünya")

    def test_not_satiri_atlanir(self):
        self.assertEqual(turler("# not\nyaz 1"), ["SATIR_SONU", "ANAHTAR", "SAYI", "SON"])

    def test_satir_numarasi(self):
        jetonlar = parcala("yaz 1\n\nyaz 2")
        self.assertEqual(jetonlar[-2].satir, 3)

    def test_kapanmayan_yazi(self):
        with self.assertRaises(MorpikHatasi) as h:
            parcala('yaz 1\nyaz "selam')
        self.assertEqual(h.exception.satir, 2)

    def test_bilinmeyen_isaret(self):
        with self.assertRaises(MorpikHatasi):
            parcala("yaz 3 @ 4")

    def test_iki_harfli_isaretler(self):
        degerler = [j.deger for j in parcala("a <= b == c != d >= e < f > g = h")]
        self.assertEqual(degerler[1:-1:2], ["<=", "==", "!=", ">=", "<", ">", "="])

    def test_turkce_harfli_anahtar_kelime(self):
        for yazim in ("eger", "eğer"):
            jeton = parcala(yazim)[0]
            self.assertEqual((jeton.tur, jeton.deger), ("ANAHTAR", "eger"))
        self.assertEqual(parcala("çağır")[0].deger, "cagir")
        self.assertEqual(parcala("yanlış")[0].deger, "yanlis")

    def test_degisken_adi_turkce_harfli(self):
        jeton = parcala("sayı")[0]
        self.assertEqual((jeton.tur, jeton.deger), ("KELIME", "sayı"))

    def test_tek_tirnak_ipucu(self):
        with self.assertRaises(MorpikHatasi) as h:
            parcala("yaz 'selam'")
        self.assertIn("çift tırnak", h.exception.mesaj)

    def test_bozuk_sayi(self):
        with self.assertRaises(MorpikHatasi):
            parcala("yaz 1.2.3")


if __name__ == "__main__":
    unittest.main()
