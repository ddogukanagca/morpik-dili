import unittest

from morpik import calistir


def cikti(kod):
    sonuc = calistir(kod)
    assert sonuc["hata"] is None, sonuc["hata"]
    return sonuc["cikti"]


class YorumlayiciTesti(unittest.TestCase):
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

    def test_yazi_ile_carpma_hatasi(self):
        self.assertEqual(calistir('yaz "a" * 3')["hata"]["satir"], 1)

    def test_yazim_hatasi_hic_calistirmaz(self):
        # 3. satırdaki parantez hatası yüzünden program hiç başlamaz
        sonuc = calistir("yaz 1\nyaz 2\nyaz (3")
        self.assertEqual(sonuc["cikti"], [])
        self.assertEqual(sonuc["hata"]["satir"], 3)


if __name__ == "__main__":
    unittest.main()
