# Morpik dili

Türkçe komutlu küçük bir programlama dili. Dilin kendisi Python ile yazıldı; Pyodide sayesinde tarayıcıda çalışıyor, sunucu gerekmiyor. Siteye girip kodunu yazıyor, Çalıştır'a basıyorsun.

**[Canlı demoyu aç](https://ddogukanagca.github.io/morpik-dili/)**

![Morpik dili, koyu mod: sayı tahmin oyunu](ekran.png)

## Neler yapıyor?

- Türkçe komutlarla program yazılıyor: `yaz`, `sor`, `eger`, `tekrarla`, `surece`, `fonksiyon`...
- Komutlar Türkçe harfle de harfsiz de yazılabiliyor: `eğer` ve `eger` aynı
- Hatalar satır numarasıyla, anlaşılır Türkçe ile gösteriliyor; yanlış yazılan kelimeye öneri geliyor
- Program soru sorunca cevap terminalin içine yazılıyor
- Sonsuz döngüler ve dev sayılar sayfayı dondurmadan durduruluyor
- Birden çok dosya sekmelerde açılabiliyor; kodlar tarayıcıda saklanıyor
- Ayarlar listesinde her komutun örneği ve hazır örnek programlar var
- Morpik kod yazılırken düşünüyor, çalışırken tarıyor, hatada sinirleniyor, başarıda rahatlıyor
- Koyu ve aydınlık mod var; seçimi hatırlıyor

## Dilin kısa turu

```
# not satırı: çalışmaz
yaz "Merhaba dünya"
yaz 2 + 3 * 4               # 14

ad = sor "Adın ne?"
yaz "Selam " + ad

yas = sor "Kaç yaşındasın?"
eger yas >= 18 {
    yaz "Yetişkin"
} degilse {
    yaz "Çocuk"
}

tekrarla 3 { yaz "Selam" }

i = 1
surece i <= 5 {
    yaz i
    i = i + 1
}

fonksiyon topla(a, b) {
    dondur a + b
}
yaz cagir topla(3, 4)       # 7

zar = rastgele(1, 6)
```

## Komutlar

| Komut | Ne yapar? | Örnek |
|---|---|---|
| `yaz` | Ekrana yazar | `yaz "Sonuç: " + 42` |
| `x = ...` | Değişkene değer verir | `yas = 15` |
| `sor` | Kullanıcıya sorar; cevap sayıysa sayı olur | `ad = sor "Adın ne?"` |
| `eger` / `degilse` | Koşula göre karar verir | `eger x > 3 { ... } degilse { ... }` |
| `tekrarla` | Belli sayıda tekrarlar | `tekrarla 3 { ... }` |
| `surece` | Koşul doğru oldukça tekrarlar | `surece i <= 5 { ... }` |
| `fonksiyon` / `dondur` | Kendi komutunu yapar, sonuç döndürür | `fonksiyon topla(a, b) { dondur a + b }` |
| `cagir` | Kendi fonksiyonunu çalıştırır | `cagir topla(3, 4)` |
| `rastgele` | İki sayı arasında rastgele tam sayı | `rastgele(1, 10)` |
| `+ - * / %` | Dört işlem ve kalan | `7 % 2` |
| `== != < > <= >=` | Karşılaştırır | `yas >= 18` |
| `ve` / `veya` / `degil` | Koşulları birleştirir | `x > 1 ve x < 5` |
| `dogru` / `yanlis` | Evet ya da hayır değeri | `bitti = yanlis` |
| `#` | Not; çalışmaz | `# açıklama` |

## Hata mesajları

Morpik hatayı yalnız göstermiyor, nasıl düzeltileceğini de söylüyor:

| Yazılan | Morpik'in cevabı |
|---|---|
| `yz "selam"` | 'yz' diye bir komut yok. 'yaz' mı demek istedin? |
| `print("selam")` | 'print' diye bir fonksiyon yok. Morpik'te print yerine yaz yazılır. |
| `eger x = 1 { }` | Karşılaştırmak için == yaz; tek = değer vermek içindir. |
| `yaz 5 / 0` | Sıfıra bölünemez. |
| `x = 3,5` | Ondalık sayılarda virgül değil nokta kullanılır: 3.5 |
| `surece dogru { }` | Program çok uzun sürdü ve durduruldu. Sonsuz döngü olabilir... |

## Aydınlık mod

Hata olunca satır kırmızı olur, Morpik sinirlenip kızarır.

![Morpik dili, aydınlık mod: hatalı satır ve sinirli Morpik](ekran-aydinlik.png)

## Komut listesi

Dişliye basınca komutlar açılıyor; üstüne gelince örneği görünüyor.

![Komut listesi ve örnek kullanım](ekran-komutlar.png)

## Nasıl çalışıyor?

Kod üç aşamadan geçiyor; her aşamanın kendi dosyası var:

1. **Lexer** (`dil/lexer.py`): kodu harf harf okur, parçalara ayırır: `yaz 2 + 3` → `[yaz] [2] [+] [3]`
2. **Parser** (`dil/parser.py`): parçalardan işlem sırasına göre bir ağaç kurar; çarpma toplamadan önce gelir
3. **Yorumlayıcı** (`dil/yorumlayici.py`): ağacı gezer ve her parçayı çalıştırır

Tarayıcıda bu Python dosyaları Pyodide'in içine konuyor ve aynen terminaldeki gibi çalışıyor. Python ekranı bilmiyor: çıktıyı ve hatayı veri olarak veriyor, gerisini JavaScript gösteriyor.

## Dosyalar

```
morpik.py            parçaları bağlar; terminalden çalıştırmak için de kullanılır
dil/                 dilin kendisi (Python)
  lexer.py  parser.py  agac.py  yorumlayici.py
  degerler.py  hazir.py  oneriler.py  hata.py  ayarlar.py
testler/             93 küçük test
ornekler/            örnek programlar (.mp)
index.html           site
site/                sitenin görünümü ve JavaScript'i (editör, sekmeler, terminal, Morpik)
```

## Nasıl çalıştırılır?

En kolayı [canlı demo](https://ddogukanagca.github.io/morpik-dili/).

Bilgisayarda açmak için klasörde bir sunucu başlat ve tarayıcıda `http://localhost:8000` adresine git (index.html dosyasına çift tıklamak çalışmaz):

```
py -m http.server 8000
```

Bir programı terminalde çalıştırmak:

```
py morpik.py ornekler/sayi-tahmin.mp
```

Testleri çalıştırmak:

```
py -m unittest discover -s testler
```

## Sınırlar

- Listeler yok; dosya, internet ve sınıflar da yok
- Yazının içine çift tırnak (`"`) konamıyor
- Bir program en çok 100.000 adım atabiliyor, sayılar en çok 1000 basamak olabiliyor
- Terminalde soru sormayı Chrome, Edge ve Firefox destekliyor; desteklemeyen tarayıcılarda (ör. Safari) tarayıcının soru penceresi açılıyor
