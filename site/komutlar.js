// Ayarlar listesinde görünen komutlar ve örnek programlar.
// Dile yeni komut eklenince buraya da eklenir.
const KOMUTLAR = [
  { ad: "yaz", aciklama: "Ekrana yazar", ornek: 'yaz "Merhaba dünya"\nyaz 2 + 3 * 4\nyaz "Sonuç: " + 42' },
  { ad: "x = ...", aciklama: "Değişkene değer verir", ornek: "yas = 15\nyas = yas + 1\nyaz yas" },
  { ad: "sor", aciklama: "Kullanıcıya soru sorar", ornek: 'ad = sor "Adın ne?"\nyaz "Selam " + ad' },
  {
    ad: "eger / degilse",
    aciklama: "Koşula göre karar verir",
    ornek: 'yas = sor "Kaç yaşındasın?"\neger yas >= 18 {\n    yaz "Yetişkin"\n} degilse {\n    yaz "Çocuk"\n}',
  },
  { ad: "tekrarla", aciklama: "Belli sayıda tekrarlar", ornek: 'tekrarla 3 {\n    yaz "Selam"\n}' },
  {
    ad: "surece",
    aciklama: "Koşul doğru oldukça tekrarlar",
    ornek: "i = 1\nsurece i <= 5 {\n    yaz i\n    i = i + 1\n}",
  },
  {
    ad: "fonksiyon / dondur",
    aciklama: "Kendi komutunu yapar",
    ornek: "fonksiyon topla(a, b) {\n    dondur a + b\n}\nyaz cagir topla(3, 4)",
  },
  {
    ad: "cagir",
    aciklama: "Kendi fonksiyonunu çalıştırır",
    ornek: 'fonksiyon selamla(ad) {\n    yaz "Selam " + ad\n}\ncagir selamla("Ayşe")',
  },
  { ad: "rastgele", aciklama: "Rastgele sayı verir", ornek: 'zar = rastgele(1, 6)\nyaz "Zar: " + zar' },
  {
    ad: "+ - * / %",
    aciklama: "Dört işlem ve kalan",
    ornek: "yaz 7 + 2\nyaz 7 - 2\nyaz 7 * 2\nyaz 7 / 2\nyaz 7 % 2   # kalan",
  },
  {
    ad: "== != < > <= >=",
    aciklama: "Karşılaştırır",
    ornek: 'yaz 3 > 2       # doğru\nyaz 3 == 4      # yanlış\nyaz "a" != "b"  # doğru',
  },
  {
    ad: "ve / veya / degil",
    aciklama: "Koşulları birleştirir",
    ornek: "yas = 15\nyaz yas > 12 ve yas < 20\nyaz yas < 5 veya yas > 10\nyaz degil yanlis",
  },
  {
    ad: "dogru / yanlis",
    aciklama: "Evet ya da hayır değeri",
    ornek: 'bitti = yanlis\neger degil bitti {\n    yaz "Devam ediyoruz"\n}',
  },
  { ad: "#", aciklama: "Not; çalışmaz", ornek: '# Bu satır bir not\nyaz "Notlar çalışmaz"' },
];

const ORNEKLER = [
  { ad: "Merhaba dünya", dosya: "ornekler/merhaba.mp" },
  { ad: "Sayı tahmin oyunu", dosya: "ornekler/sayi-tahmin.mp" },
  { ad: "Fonksiyonlar", dosya: "ornekler/fonksiyonlar.mp" },
  { ad: "Çarpım tablosu", dosya: "ornekler/carpim-tablosu.mp" },
];
