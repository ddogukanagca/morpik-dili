// Sitenin bütün ayarları tek yerde.
const AYARLAR = {
  // Python'u tarayıcıda çalıştıran Pyodide'in adresi
  PYODIDE_ADRESI: "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/",

  // Pyodide'in içine konacak Morpik dili dosyaları
  PYTHON_DOSYALARI: [
    "morpik.py",
    "dil/__init__.py",
    "dil/hata.py",
    "dil/ayarlar.py",
    "dil/lexer.py",
    "dil/agac.py",
    "dil/parser.py",
    "dil/degerler.py",
    "dil/hazir.py",
    "dil/oneriler.py",
    "dil/yorumlayici.py",
  ],

  // İlk gelen kişinin editöründe hazır duran kod
  ILK_KOD: 'yaz "Merhaba dünya"\n',

  // Tarayıcıda saklama adları
  SEKME_ANAHTARI: "morpik-sekmeler",
  KOD_ANAHTARI: "morpik-kod", // ilk sürümün tek kodu; sekmelere taşınır
  TEMA_ANAHTARI: "morpik-tema",
  TERMINAL_ANAHTARI: "morpik-terminal-boyu",

  // Morpik'in büyüklüğü (1 piksel = kaç ekran pikseli)
  MORPIK_OLCEGI: 3,

  // Morpik'in tepki süreleri (milisaniye)
  DUSUNME_SURESI: 1200, // yazma durduktan sonra düşünmeyi bırakır
  RAHAT_SURESI: 2500, // başarıdan sonra rahat kalır
  KIZARMA_SURESI: 2000, // kızarma gelir ya da gider
  TARAMA_SURESI: 600, // çalıştırmadan önce taradığı görünsün

  // Tarayıcı terminalde beklemeyi bilmiyorsa soru penceresi açılır;
  // pencerede, sorudan önce gösterilecek son çıktı satırı sayısı
  SORU_ONCESI_SATIR: 8,
};
