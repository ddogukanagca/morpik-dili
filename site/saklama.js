// Tarayıcıda saklama. Tarayıcı izin vermezse (bazı gizli pencereler, dolu depo) hata
// vermek yerine sessizce geçer; site yine çalışır, yalnız kayıt tutulmaz.
const Saklama = {
  al(ad) {
    try {
      return localStorage.getItem(ad);
    } catch {
      return null;
    }
  },
  koy(ad, deger) {
    try {
      localStorage.setItem(ad, deger);
    } catch {
      // kaydedilemedi
    }
  },
  sil(ad) {
    try {
      localStorage.removeItem(ad);
    } catch {
      // silinemedi
    }
  },
};
