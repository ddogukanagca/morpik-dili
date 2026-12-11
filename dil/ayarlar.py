"""Morpik dilinin bütün ayarları tek yerde."""

# Sonsuz döngüye karşı: program en çok bu kadar adım atabilir, sonra durdurulur.
ADIM_SINIRI = 100_000

# Fonksiyonlar en çok bu kadar iç içe çağrılabilir (kendini durmadan çağıran fonksiyona karşı).
CAGRI_SINIRI = 100

# Bir sayı en çok bu kadar basamaklı olabilir; yoksa x = x * x gibi bir döngü sayfayı dondurur.
BASAMAK_SINIRI = 1000
