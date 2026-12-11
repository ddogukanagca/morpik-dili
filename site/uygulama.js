// Ana dosya: düğmeleri, editörü, sekmeleri, terminali, Morpik'i ve Python bağlantısını birbirine bağlar.
(function () {
  const $ = (id) => document.getElementById(id);

  const morpik = Morpik.ekle($("morpik-yeri"), AYARLAR.MORPIK_OLCEGI, {
    kizarmaSuresi: AYARLAR.KIZARMA_SURESI,
    rahatSuresi: AYARLAR.RAHAT_SURESI,
  });

  const editor = Editor.kur(
    { alan: $("kod"), numaralar: $("satir-numaralari"), bant: $("hata-bandi"), dalga: $("hata-dalgasi") },
    { degisti: kodDegisti, imlec: (satir, sutun) => ($("imlec-yeri").textContent = `Satır ${satir}, Sütun ${sutun}`) },
  );

  const sekmeler = Sekmeler.kur(
    { liste: $("sekme-listesi"), arti: $("yeni-sekme") },
    {
      kodAl: () => editor.deger(),
      kodVer: (kod) => {
        editor.degerVer(kod);
        editor.odaklan();
      },
    },
  );

  const terminal = Terminal.kur({
    bolum: $("terminal"),
    cikti: $("cikti"),
    rozet: $("hata-sayisi"),
    tutamak: $("terminal-tutamak"),
  });

  let hazir = false;
  let calisiyor = false;
  let dusunmeSayaci = 0;
  let kayitSayaci = 0;

  function durum(yazi, hatali = false) {
    $("durum-yazisi").textContent = yazi;
    $("durum-cubugu").classList.toggle("hatali", hatali);
  }

  // ---------- kod değişince ----------

  function kodDegisti() {
    clearTimeout(kayitSayaci);
    kayitSayaci = setTimeout(sekmeler.kaydet, 300);
    if (calisiyor) return;
    morpik.dusun();
    clearTimeout(dusunmeSayaci);
    dusunmeSayaci = setTimeout(morpik.normal, AYARLAR.DUSUNME_SURESI);
  }

  // ---------- çalıştır düğmesi ----------

  const dugme = $("calistir-dugmesi");

  // hal: "hazir" | "calisiyor" | "bekliyor" (program soruya cevap bekliyor: düğme Durdur olur)
  function dugmeHali(hal) {
    const bekliyor = hal === "bekliyor";
    dugme.classList.toggle("durdur", bekliyor);
    $("calistir-ikonu").textContent = bekliyor ? "stop" : "play_arrow";
    $("calistir-yazisi").textContent = bekliyor ? "Durdur" : "Çalıştır";
    dugme.dataset.ipucu = bekliyor ? "Programı durdur" : "Ctrl+Enter";
    dugme.disabled = !hazir || hal === "calisiyor";
  }

  const bekle = (ms) => new Promise((tamam) => setTimeout(tamam, ms));

  async function calistir() {
    if (!hazir || calisiyor) return;
    calisiyor = true;
    dugmeHali("calisiyor");
    clearTimeout(dusunmeSayaci);
    terminal.temizle();
    editor.hataKaldir();
    durum("Çalışıyor...");
    morpik.tara();
    await bekle(AYARLAR.TARAMA_SURESI);

    const sekmeNo = sekmeler.etkinNo();
    const sonYazilanlar = [];
    let durduruldu = false;
    let beklemeSuresi = 0;
    const bas = performance.now();

    // Terminalde sor: program cevap gelene kadar bekler, sayfa kilitlenmez.
    async function terminaldenSor(soru) {
      dugmeHali("bekliyor");
      durum("Cevap bekleniyor...");
      morpik.normal();
      const soruBasi = performance.now();
      const cevap = await terminal.soruSor(soru);
      beklemeSuresi += performance.now() - soruBasi;
      if (cevap === null) durduruldu = true;
      dugmeHali("calisiyor");
      durum("Çalışıyor...");
      morpik.tara();
      return cevap;
    }

    // Tarayıcı beklemeyi bilmiyorsa: soru penceresi. Açıkken sayfa çizilmediği için
    // son yazılanlar pencerenin içinde de görünür.
    function pencereyleSor(soru) {
      const onceki = sonYazilanlar.slice(-AYARLAR.SORU_ONCESI_SATIR).join("\n");
      sonYazilanlar.length = 0;
      const cevap = prompt((onceki ? onceki + "\n\n" : "") + (soru || "Cevabın?"), "");
      const satir = terminal.yaz(soru ? soru + " " : "", "soru");
      if (cevap === null) {
        durduruldu = true;
      } else {
        const cevapYeri = document.createElement("span");
        cevapYeri.className = "cevap";
        cevapYeri.textContent = cevap;
        satir.appendChild(cevapYeri);
      }
      return cevap;
    }

    let sonuc;
    try {
      sonuc = await Calistirici.calistir(editor.deger(), {
        yaz(metin) {
          terminal.yaz(metin);
          sonYazilanlar.push(metin);
        },
        sor: Calistirici.soruBekleyebilir ? terminaldenSor : pencereyleSor,
      });
    } catch (hata) {
      console.error(hata);
      sonuc = { cikti: [], hata: { satir: null, mesaj: "Morpik'in içinde beklenmedik bir sorun çıktı." } };
    }
    const sure = (performance.now() - bas - beklemeSuresi) / 1000;

    if (durduruldu) {
      terminal.yaz("Program durduruldu.", "bilgi");
      durum("Durduruldu");
      morpik.normal();
    } else if (sonuc.hata) {
      const { satir, mesaj } = sonuc.hata;
      terminal.yaz((satir ? `${satir}. satırda hata: ` : "Hata: ") + mesaj, "hata-kutusu");
      terminal.hataSayisi(1);
      if (sekmeler.etkinNo() === sekmeNo) editor.hataGoster(satir); // bu arada başka sekmeye geçilmediyse
      durum(satir ? `1 hata · ${satir}. satır` : "1 hata", true);
      morpik.sinirlen();
    } else {
      if (sonuc.cikti.length === 0) terminal.yaz("(Program bir şey yazdırmadı.)", "bilgi");
      durum(`Çalıştı · ${sure.toFixed(2).replace(".", ",")} sn`);
      morpik.rahatla();
    }
    calisiyor = false;
    dugmeHali("hazir");
  }

  dugme.addEventListener("click", () => {
    if (dugme.classList.contains("durdur")) terminal.soruyuIptalEt();
    else calistir();
  });
  document.addEventListener("keydown", (olay) => {
    if ((olay.ctrlKey || olay.metaKey) && olay.key === "Enter") {
      olay.preventDefault();
      calistir();
    }
    // Ctrl+S: kod zaten kendiliğinden saklanıyor; tarayıcının "sayfayı kaydet" penceresi açılmasın
    if ((olay.ctrlKey || olay.metaKey) && olay.key.toLowerCase() === "s") {
      olay.preventDefault();
      sekmeler.kaydet();
      const oncekiYazi = $("durum-yazisi").textContent;
      const oncekiHatali = $("durum-cubugu").classList.contains("hatali");
      durum("Kaydedildi", oncekiHatali);
      setTimeout(() => {
        if ($("durum-yazisi").textContent === "Kaydedildi") durum(oncekiYazi, oncekiHatali);
      }, 1500);
    }
  });

  // ---------- terminali temizle ----------

  $("temizle-dugmesi").addEventListener("click", () => {
    if (calisiyor) return;
    terminal.temizle();
    editor.hataKaldir();
    if (hazir) durum("Hazır");
    morpik.normal();
  });

  // ---------- koyu / aydınlık ----------

  function temaGoster() {
    const koyu = document.documentElement.dataset.tema === "koyu";
    $("tema-ikonu").textContent = koyu ? "light_mode" : "dark_mode";
    $("tema-dugmesi").dataset.ipucu = koyu ? "Aydınlık moda geç" : "Koyu moda geç";
  }
  $("tema-dugmesi").addEventListener("click", () => {
    const yeni = document.documentElement.dataset.tema === "koyu" ? "aydinlik" : "koyu";
    document.documentElement.dataset.tema = yeni;
    Saklama.koy(AYARLAR.TEMA_ANAHTARI, yeni);
    temaGoster();
  });
  temaGoster();

  // ---------- ayarlar: komutlar ve örnekler ----------

  const ANAHTAR = new Set(["yaz", "sor", "eger", "degilse", "tekrarla", "surece", "fonksiyon", "dondur",
    "cagir", "ve", "veya", "degil", "dogru", "yanlis", "rastgele"]);
  const asciiYap = (k) => k.replace(/[çğıöşü]/g, (h) => ({ ç: "c", ğ: "g", ı: "i", ö: "o", ş: "s", ü: "u" })[h]);
  const kacir = (m) => m.replace(/[&<>]/g, (h) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[h]);

  // Örnek kodu renklendirir: komutlar mor, yazılar renkli, notlar soluk.
  function renklendir(kod) {
    return kod.replace(/("[^"\n]*"?)|(#[^\n]*)|([A-Za-zÇĞİÖŞÜçğıöşü_][\wÇĞİÖŞÜçğıöşü]*)|([^"#A-Za-zÇĞİÖŞÜçğıöşü_]+)/g,
      (parca, yazi, not, kelime) => {
        if (yazi) return `<span class="renk-metin">${kacir(yazi)}</span>`;
        if (not) return `<span class="renk-not">${kacir(not)}</span>`;
        if (kelime && ANAHTAR.has(asciiYap(kelime))) return `<span class="renk-komut">${kelime}</span>`;
        return kacir(parca);
      });
  }

  const liste = $("ayarlar-listesi");
  const kutu = $("ornek-kutusu");

  function ornekGoster(baslik, kod) {
    $("ornek-basligi").textContent = baslik;
    $("ornek-kodu").innerHTML = renklendir(kod);
    kutu.hidden = false;
  }

  for (const komut of KOMUTLAR) {
    const satir = document.createElement("div");
    satir.className = "liste-satiri";
    satir.tabIndex = 0;
    satir.innerHTML = `<code></code><span class="aciklama"></span>`;
    satir.querySelector("code").textContent = komut.ad;
    satir.querySelector(".aciklama").textContent = komut.aciklama;
    const goster = () => ornekGoster("Örnek kullanım", komut.ornek);
    satir.addEventListener("mouseenter", goster);
    satir.addEventListener("focus", goster);
    $("komut-listesi").appendChild(satir);
  }

  const ornekKodlari = {};
  async function ornekGetir(ornek) {
    if (!(ornek.dosya in ornekKodlari)) {
      const cevap = await fetch(ornek.dosya, { cache: "no-cache" });
      if (!cevap.ok) throw new Error(ornek.dosya + " yüklenemedi");
      ornekKodlari[ornek.dosya] = await cevap.text();
    }
    return ornekKodlari[ornek.dosya];
  }

  for (const ornek of ORNEKLER) {
    const satir = document.createElement("button");
    satir.className = "liste-satiri";
    satir.textContent = ornek.ad;
    const goster = async () => {
      try {
        ornekGoster(ornek.ad + " · tıkla, yeni sekmede açılsın", await ornekGetir(ornek));
      } catch {
        ornekGoster(ornek.ad, "# Örnek yüklenemedi");
      }
    };
    satir.addEventListener("mouseenter", goster);
    satir.addEventListener("focus", goster);
    satir.addEventListener("click", async () => {
      let kod;
      try {
        kod = await ornekGetir(ornek);
      } catch {
        return;
      }
      listeyiKapat();
      sekmeler.dosyaAc(ornek.dosya.split("/").pop(), kod);
    });
    $("ornek-listesi").appendChild(satir);
  }

  function listeyiAc() {
    liste.hidden = false;
    $("ayarlar-dugmesi").setAttribute("aria-expanded", "true");
  }
  function listeyiKapat() {
    liste.hidden = true;
    kutu.hidden = true;
    $("ayarlar-dugmesi").setAttribute("aria-expanded", "false");
  }
  $("ayarlar-dugmesi").addEventListener("click", () => (liste.hidden ? listeyiAc() : listeyiKapat()));
  liste.addEventListener("mouseleave", () => (kutu.hidden = true));
  document.addEventListener("click", (olay) => {
    if (!liste.hidden && !olay.target.closest(".ayarlar-kap")) listeyiKapat();
  });
  document.addEventListener("keydown", (olay) => {
    if (olay.key === "Escape" && !liste.hidden) {
      listeyiKapat();
      $("ayarlar-dugmesi").focus();
    }
  });

  // ---------- sayfadan çıkarken ----------

  window.addEventListener("beforeunload", (olay) => {
    sekmeler.kaydet();
    olay.preventDefault();
    olay.returnValue = ""; // pencerenin yazısını tarayıcı belirler
  });

  // ---------- Python'u hazırla ----------

  terminal.yaz("Morpik hazırlanıyor...", "bilgi");
  Calistirici.hazirla()
    .then(() => {
      hazir = true;
      terminal.temizle();
      durum("Hazır");
      dugmeHali("hazir");
    })
    .catch((hata) => {
      console.error(hata);
      terminal.temizle();
      terminal.yaz("Morpik hazırlanamadı. İnternet bağlantını kontrol edip sayfayı yenile.", "hata-kutusu");
      durum("Hazırlanamadı", true);
      dugme.dataset.ipucu = "Morpik hazırlanamadı";
    });
})();
