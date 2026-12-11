"""Morpik dilindeki bütün hatalar bu sınıfla bildirilir."""


class MorpikHatasi(Exception):
    """Kullanıcının kodundaki bir yanlış: hangi satırda olduğu ve ne olduğu."""

    def __init__(self, satir, mesaj):
        super().__init__(f"{satir}. satırda hata: {mesaj}")
        self.satir = satir
        self.mesaj = mesaj
