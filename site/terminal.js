// Terminal: çıktı satırları, hata sayısı, terminalin içinde soru sorma, sürükleyerek boyutlama.
// Morpik dilini bilmez; yalnız yazıyla ve kullanıcının cevabıyla uğraşır.
const Terminal = (function () {
  function kur({ bolum, cikti, rozet, tutamak }) {
    let bekleyenSoru = null; // { girdi, bitir }
    let kaydirmaSirada = false;

    // En alta kaydırma, ekran çizilmeden hemen önce bir kez yapılır. Her satırda yapılsa
    // tarayıcı her seferinde sayfayı yeniden ölçer ve binlerce satırlık çıktıda donar.
    function asagiKaydir() {
      if (kaydirmaSirada) return;
      kaydirmaSirada = true;
      requestAnimationFrame(() => {
        kaydirmaSirada = false;
        cikti.scrollTop = cikti.scrollHeight;
      });
    }

    function yaz(metin, sinif) {
      const satir = document.createElement("div");
      if (sinif) satir.className = sinif;
      satir.textContent = metin;
      cikti.appendChild(satir);
      asagiKaydir();
      return satir;
    }

    function hataSayisi(sayi) {
      rozet.textContent = sayi;
      rozet.hidden = sayi === 0;
    }

    function temizle() {
      cikti.textContent = "";
      hataSayisi(0);
    }

    // ---------- soru ----------

    // Soruyu terminale yazar, altına cevap kutusu koyar.
    // Enter'a basılınca cevabı, Esc'e basılınca ya da iptal edilince null döndürür.
    function soruSor(soru) {
      return new Promise((coz) => {
        const satir = yaz(soru ? soru + " " : "", "soru");
        const girdi = document.createElement("input");
        girdi.className = "soru-girdi";
        girdi.autocomplete = "off";
        girdi.spellcheck = false;
        girdi.setAttribute("aria-label", soru || "Cevabın");
        satir.appendChild(girdi);
        cikti.scrollTop = cikti.scrollHeight;
        girdi.focus();

        const bitir = (cevap) => {
          bekleyenSoru = null;
          girdi.remove();
          if (cevap !== null) {
            const cevapYeri = document.createElement("span");
            cevapYeri.className = "cevap";
            cevapYeri.textContent = cevap;
            satir.appendChild(cevapYeri);
          }
          coz(cevap);
        };
        girdi.addEventListener("keydown", (olay) => {
          if (olay.key === "Enter") {
            olay.preventDefault();
            bitir(girdi.value);
          } else if (olay.key === "Escape") {
            olay.preventDefault();
            bitir(null);
          }
        });
        bekleyenSoru = { girdi, bitir };
      });
    }

    function soruyuIptalEt() {
      if (bekleyenSoru) bekleyenSoru.bitir(null);
    }

    // terminalin boş bir yerine tıklanınca cevap kutusuna dön
    cikti.addEventListener("click", () => {
      if (bekleyenSoru && !getSelection().toString()) bekleyenSoru.girdi.focus();
    });

    // ---------- boyutlandırma ----------

    function boyVer(boy) {
      const enCok = window.innerHeight - 58 - 36 - 24 - 90; // araç çubuğu, sekmeler, durum çubuğu, kod için yer
      const yeniBoy = Math.round(Math.max(70, Math.min(enCok, boy)));
      bolum.style.height = yeniBoy + "px";
      return yeniBoy;
    }

    const kayitli = Number(Saklama.al(AYARLAR.TERMINAL_ANAHTARI));
    if (kayitli) boyVer(kayitli);

    tutamak.addEventListener("pointerdown", (olay) => {
      olay.preventDefault();
      tutamak.setPointerCapture(olay.pointerId);
      tutamak.classList.add("surukleniyor");
      document.body.classList.add("surukleniyor");
      const basY = olay.clientY;
      const basBoy = bolum.getBoundingClientRect().height;

      const hareket = (e) => boyVer(basBoy + (basY - e.clientY));
      const birak = () => {
        tutamak.removeEventListener("pointermove", hareket);
        tutamak.classList.remove("surukleniyor");
        document.body.classList.remove("surukleniyor");
        Saklama.koy(AYARLAR.TERMINAL_ANAHTARI, Math.round(bolum.getBoundingClientRect().height));
      };
      tutamak.addEventListener("pointermove", hareket);
      tutamak.addEventListener("pointerup", birak, { once: true });
      tutamak.addEventListener("pointercancel", birak, { once: true });
    });

    tutamak.addEventListener("dblclick", () => {
      bolum.style.height = "";
      Saklama.sil(AYARLAR.TERMINAL_ANAHTARI);
    });

    window.addEventListener("resize", () => {
      if (bolum.style.height) boyVer(bolum.getBoundingClientRect().height);
    });

    return { yaz, temizle, hataSayisi, soruSor, soruyuIptalEt };
  }

  return { kur };
})();
