# Sayı tahmin oyunu: Morpik 1 ile 100 arasında bir sayı tutar
gizli = rastgele(1, 100)
deneme = 0
bildi = yanlış

yaz "1 ile 100 arasında bir sayı tuttum."

sürece değil bildi {
    tahmin = sor "Tahminin?"
    deneme = deneme + 1
    eğer tahmin == gizli {
        bildi = doğru
    } değilse eğer tahmin < gizli {
        yaz "Daha büyük"
    } değilse {
        yaz "Daha küçük"
    }
}

yaz "Bildin! " + deneme + " denemede buldun."
