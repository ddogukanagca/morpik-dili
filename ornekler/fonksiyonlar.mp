# Fonksiyonlar: değer alır, iş yapar, sonuç döndürür

fonksiyon topla(a, b) {
    dondur a + b
}

fonksiyon faktoriyel(n) {
    eger n <= 1 {
        dondur 1
    }
    dondur n * cagir faktoriyel(n - 1)
}

fonksiyon cift_mi(sayi) {
    dondur sayi % 2 == 0
}

fonksiyon selamla(ad) {
    yaz "Selam " + ad + "!"
}

yaz "3 + 4 = " + cagir topla(3, 4)
yaz "5! = " + cagir faktoriyel(5)
yaz "10 çift mi? " + cagir cift_mi(10)
cagir selamla("Morpik")
