import unittest

from dil.agac import Eksi, IkiliIslem, Sayi, YazKomutu
from dil.hata import MorpikHatasi
from dil.lexer import parcala
from dil.parser import agac_kur


def kur(kod):
    return agac_kur(parcala(kod))


class ParserTesti(unittest.TestCase):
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

    def test_bos_satirlar_atlanir(self):
        self.assertEqual(len(kur("\n\nyaz 1\n\n\nyaz 2\n").komutlar), 2)

    def test_hatalar(self):
        hatali_kodlar = {
            "yaz (2 + 3": 1,  # parantez kapanmamış
            "yaz": 1,  # ne yazılacağı yok
            "yaz 1 +": 1,  # işlemin devamı yok
            "yaz 1\n3 + 4": 2,  # yaz unutulmuş
            "yaz 1 2": 1,  # fazladan şey
            "selam": 1,  # bilinmeyen komut
        }
        for kod, satir in hatali_kodlar.items():
            with self.subTest(kod=kod):
                with self.assertRaises(MorpikHatasi) as h:
                    kur(kod)
                self.assertEqual(h.exception.satir, satir)


if __name__ == "__main__":
    unittest.main()
