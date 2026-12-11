"""Site ile dil uyumlu mu? Site, Python dosyalarını site/ayarlar.js'teki listeden yükler."""

import re
import unittest
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent


class SiteTesti(unittest.TestCase):
    def test_python_dosya_listesi_tam(self):
        ayarlar = (KOK / "site" / "ayarlar.js").read_text(encoding="utf-8")
        liste = re.search(r"PYTHON_DOSYALARI:\s*\[(.*?)\]", ayarlar, re.S).group(1)
        sitedekiler = set(re.findall(r'"([^"]+\.py)"', liste))
        gercekler = {"morpik.py"} | {f"dil/{p.name}" for p in (KOK / "dil").glob("*.py")}
        self.assertEqual(sitedekiler, gercekler, "site/ayarlar.js içindeki PYTHON_DOSYALARI güncel değil")

    def test_ornek_dosyalari_var(self):
        komutlar = (KOK / "site" / "komutlar.js").read_text(encoding="utf-8")
        for dosya in re.findall(r'dosya:\s*"([^"]+)"', komutlar):
            with self.subTest(dosya=dosya):
                self.assertTrue((KOK / dosya).exists())

    def test_github_pages_alt_cizgili_dosyalari_yayinlar(self):
        # .nojekyll yoksa GitHub Pages dil/__init__.py dosyasını yayınlamaz ve site açılmaz
        self.assertTrue((KOK / ".nojekyll").exists())


if __name__ == "__main__":
    unittest.main()
