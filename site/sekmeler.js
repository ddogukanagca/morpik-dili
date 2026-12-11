// Sekmeler: birden çok program dosyası. Her sekme { ad, kod }; hepsi tarayıcıda JSON olarak saklanır.
// Açık sekmenin kodunu editör tutar; sekmeler yalnız kayıtları ve hangisinin açık olduğunu bilir.
const Sekmeler = (function () {
  function kur({ liste, arti }, { kodAl, kodVer }) {
    let veri = yukle();

    function yukle() {
      try {
        const kayit = JSON.parse(Saklama.al(AYARLAR.SEKME_ANAHTARI));
        const sekmeler = (kayit?.sekmeler || []).filter((s) => typeof s?.ad === "string" && typeof s?.kod === "string");
        if (sekmeler.length) {
          return { etkin: Math.min(Math.max(0, kayit.etkin | 0), sekmeler.length - 1), sekmeler };
        }
      } catch {
        // bozuk kayıt: baştan başla
      }
      // İlk sürümde tek bir kod saklanıyordu; varsa ilk sekme o olsun.
      const eski = Saklama.al(AYARLAR.KOD_ANAHTARI);
      return { etkin: 0, sekmeler: [{ ad: "program.mp", kod: eski ?? AYARLAR.ILK_KOD }] };
    }

    function koduSakla() {
      veri.sekmeler[veri.etkin].kod = kodAl();
    }

    function diskeYaz() {
      Saklama.koy(AYARLAR.SEKME_ANAHTARI, JSON.stringify(veri));
    }

    function kaydet() {
      koduSakla();
      diskeYaz();
    }

    // Aynı adda sekme varsa sonuna sayı ekler: program.mp → program2.mp
    function benzersizAd(ad, haric = -1) {
      const varMi = (a) => veri.sekmeler.some((s, i) => i !== haric && s.ad === a);
      if (!varMi(ad)) return ad;
      const kok = ad.replace(/\.mp$/, "").replace(/\d+$/, "");
      for (let n = 2; ; n++) if (!varMi(`${kok}${n}.mp`)) return `${kok}${n}.mp`;
    }

    function ac(i) {
      veri.etkin = i;
      kodVer(veri.sekmeler[i].kod);
      ciz();
      diskeYaz();
    }

    function sec(i) {
      if (i === veri.etkin) return;
      koduSakla();
      ac(i);
    }

    function yeni(ad, kod = "") {
      koduSakla();
      veri.sekmeler.push({ ad: benzersizAd(ad), kod });
      ac(veri.sekmeler.length - 1);
    }

    // Örnek açılınca: aynı adlı ve aynı kodlu sekme varsa ona geç, yoksa yenisini aç.
    function dosyaAc(ad, kod) {
      koduSakla();
      const var_ = veri.sekmeler.findIndex((s) => s.ad === ad && s.kod === kod);
      if (var_ >= 0) sec(var_);
      else yeni(ad, kod);
    }

    function kapat(i) {
      if (veri.sekmeler.length === 1) return;
      koduSakla();
      const sekme = veri.sekmeler[i];
      if (sekme.kod.trim() && !confirm(`${sekme.ad} kapatılsın mı? İçindeki kod silinir.`)) return;
      veri.sekmeler.splice(i, 1);
      if (i < veri.etkin || veri.etkin >= veri.sekmeler.length) veri.etkin -= 1;
      ac(Math.max(0, veri.etkin));
    }

    function adDegistir(i, adYeri) {
      const girdi = document.createElement("input");
      girdi.className = "sekme-adi-girdi";
      girdi.value = veri.sekmeler[i].ad;
      girdi.setAttribute("aria-label", "Dosya adı");
      adYeri.replaceWith(girdi);
      girdi.focus();
      girdi.setSelectionRange(0, girdi.value.replace(/\.mp$/, "").length);

      let bitti = false;
      const bitir = (kaydetsin) => {
        if (bitti) return;
        bitti = true;
        let yeniAd = girdi.value.trim().replace(/[\\/]/g, "");
        if (kaydetsin && yeniAd) {
          if (!yeniAd.endsWith(".mp")) yeniAd += ".mp";
          veri.sekmeler[i].ad = benzersizAd(yeniAd, i);
          diskeYaz();
        }
        ciz();
      };
      girdi.addEventListener("keydown", (olay) => {
        olay.stopPropagation();
        if (olay.key === "Enter") bitir(true);
        else if (olay.key === "Escape") bitir(false);
      });
      girdi.addEventListener("blur", () => bitir(true));
      girdi.addEventListener("click", (olay) => olay.stopPropagation());
      girdi.addEventListener("dblclick", (olay) => olay.stopPropagation());
    }

    function ciz() {
      liste.textContent = "";
      const tek = veri.sekmeler.length === 1;
      veri.sekmeler.forEach((sekme, i) => {
        const etkin = i === veri.etkin;
        const yer = document.createElement("div");
        yer.className = "sekme" + (etkin ? " etkin" : "") + (tek ? " tek" : "");
        yer.setAttribute("role", "tab");
        yer.setAttribute("aria-selected", etkin);
        yer.tabIndex = etkin ? 0 : -1;
        yer.title = "Adını değiştirmek için çift tıkla";
        yer.setAttribute("aria-label", sekme.ad);

        const ad = document.createElement("span");
        ad.textContent = sekme.ad;
        yer.appendChild(ad);

        if (!tek) {
          const kapatDugmesi = document.createElement("button");
          kapatDugmesi.className = "sekme-kapat";
          kapatDugmesi.setAttribute("aria-label", sekme.ad + " kapat");
          kapatDugmesi.innerHTML = '<span class="material-symbols-outlined">close</span>';
          kapatDugmesi.addEventListener("click", (olay) => {
            olay.stopPropagation();
            kapat(i);
          });
          yer.appendChild(kapatDugmesi);
        }

        yer.addEventListener("click", () => sec(i));
        yer.addEventListener("dblclick", () => adDegistir(i, ad));
        yer.addEventListener("auxclick", (olay) => {
          if (olay.button === 1) kapat(i); // farenin tekerleğiyle tıklayınca kapanır
        });
        yer.addEventListener("keydown", (olay) => {
          if (olay.key === "F2") adDegistir(i, ad);
        });
        liste.appendChild(yer);
        if (etkin) yer.scrollIntoView({ block: "nearest", inline: "nearest" });
      });
    }

    arti.addEventListener("click", () => yeni("program.mp"));
    kodVer(veri.sekmeler[veri.etkin].kod);
    ciz();

    return {
      kaydet,
      dosyaAc,
      etkinNo: () => veri.etkin,
    };
  }

  return { kur };
})();
