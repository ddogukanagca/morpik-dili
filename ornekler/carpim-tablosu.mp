# Çarpım tablosu: kullanıcının seçtiği sayı için
sayi = sor "Hangi sayının çarpım tablosu?"

i = 1
surece i <= 10 {
    yaz sayi + " x " + i + " = " + sayi * i
    i = i + 1
}

tekrarla 3 {
    yaz "*"
}
