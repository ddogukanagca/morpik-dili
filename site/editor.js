// Kod editörü: yazı alanı, satır numaraları, hatalı satır işareti, imleç yeri.
// Morpik dilini bilmez; yalnız metinle ve satırlarla uğraşır.
const Editor = (function () {
  function kur({ alan, numaralar, bant, dalga }, olaylar) {
    let hataSatiri = null;
    let yazilanNumaralar = "";
    let harfGenisligi = 8;

    function olcu() {
      const stil = getComputedStyle(alan);
      return {
        satir: parseFloat(stil.lineHeight),
        ust: parseFloat(stil.paddingTop),
        sol: parseFloat(stil.paddingLeft),
      };
    }

    function harfOlc() {
      const tuval = document.createElement("canvas").getContext("2d");
      tuval.font = getComputedStyle(alan).font;
      harfGenisligi = tuval.measureText("MMMMMMMMMM").width / 10;
    }

    const satirlar = () => alan.value.split("\n");

    // ---------- satır numaraları ----------

    function numaralariYaz() {
      const sayi = satirlar().length;
      let html = "";
      for (let i = 1; i <= sayi; i++) html += (i === hataSatiri ? `<span class="hatali">${i}</span>` : i) + "\n";
      if (html !== yazilanNumaralar) {
        numaralar.innerHTML = html;
        yazilanNumaralar = html;
      }
    }

    function kaydir() {
      numaralar.style.transform = `translateY(${-alan.scrollTop}px)`;
      if (hataSatiri !== null) isaretiYerlestir();
    }

    // ---------- hatalı satır ----------

    function isaretiYerlestir() {
      const o = olcu();
      const tepe = o.ust + (hataSatiri - 1) * o.satir - alan.scrollTop;
      bant.style.top = tepe + "px";

      // dalgalı çizgi yalnız yazının altında: baştaki boşluklardan satır sonuna
      const metin = (satirlar()[hataSatiri - 1] || "").replace(/\t/g, "    ");
      const bas = metin.length - metin.trimStart().length;
      const uzunluk = Math.max(metin.trimEnd().length - bas, 1);
      dalga.style.top = tepe + o.satir - 4 + "px";
      dalga.style.left = o.sol + bas * harfGenisligi - alan.scrollLeft + "px";
      dalga.style.width = uzunluk * harfGenisligi + "px";
    }

    function hataGoster(satir) {
      if (!satir) return;
      hataSatiri = Math.min(satir, satirlar().length);
      bant.hidden = false;
      dalga.hidden = false;
      numaralariYaz();
      const o = olcu();
      const tepe = o.ust + (hataSatiri - 1) * o.satir;
      if (tepe < alan.scrollTop || tepe + o.satir > alan.scrollTop + alan.clientHeight) {
        alan.scrollTop = tepe - alan.clientHeight / 3;
      }
      kaydir();
    }

    function hataKaldir() {
      if (hataSatiri === null) return;
      hataSatiri = null;
      bant.hidden = true;
      dalga.hidden = true;
      numaralariYaz();
    }

    // ---------- yazarken kolaylıklar ----------

    function metinKoy(metin) {
      // execCommand, Ctrl+Z ile geri alınabilsin diye; olmazsa düz yol
      if (!document.execCommand("insertText", false, metin)) {
        alan.setRangeText(metin, alan.selectionStart, alan.selectionEnd, "end");
        alan.dispatchEvent(new Event("input"));
      }
    }

    alan.addEventListener("keydown", (olay) => {
      if (olay.ctrlKey || olay.metaKey || olay.altKey) return;
      const bas = alan.selectionStart;
      const satirBasi = alan.value.lastIndexOf("\n", bas - 1) + 1;
      const solu = alan.value.slice(satirBasi, bas);

      if (olay.key === "Tab" && !olay.shiftKey) {
        olay.preventDefault();
        metinKoy("    ");
      } else if (olay.key === "Enter") {
        // yeni satır, üstteki satırın girintisiyle başlasın; { ile bittiyse bir adım içeriden
        olay.preventDefault();
        let girinti = solu.match(/^ */)[0];
        if (solu.trimEnd().endsWith("{")) girinti += "    ";
        metinKoy("\n" + girinti);
      }
    });

    // } yazınca satır bir adım geri çekilsin. Tuşa değil yazılan karaktere bakılır:
    // Türkçe klavyede } AltGr ile yazılır ve tarayıcı bunu Ctrl+Alt diye bildirir.
    alan.addEventListener("beforeinput", (olay) => {
      if (olay.inputType !== "insertText" || olay.data !== "}") return;
      const bas = alan.selectionStart;
      const satirBasi = alan.value.lastIndexOf("\n", bas - 1) + 1;
      if (bas !== alan.selectionEnd || !/^ {4,}$/.test(alan.value.slice(satirBasi, bas))) return;
      olay.preventDefault();
      alan.setSelectionRange(bas - 4, bas);
      metinKoy("}");
    });

    // ---------- imleç yeri ----------

    function imlecBildir() {
      const once = alan.value.slice(0, alan.selectionStart);
      const satir = once.split("\n").length;
      const sutun = once.length - once.lastIndexOf("\n");
      olaylar.imlec(satir, sutun);
    }

    alan.addEventListener("input", () => {
      hataKaldir();
      numaralariYaz();
      imlecBildir();
      olaylar.degisti();
    });
    alan.addEventListener("scroll", kaydir);
    alan.addEventListener("keyup", imlecBildir);
    alan.addEventListener("click", imlecBildir);
    window.addEventListener("resize", kaydir);
    document.fonts.ready.then(() => {
      harfOlc();
      kaydir();
    });
    harfOlc();

    return {
      deger: () => alan.value,
      // geriAlinabilir: true ise Ctrl+Z ile eski koda dönülebilir
      degerVer(kod, geriAlinabilir = false) {
        if (geriAlinabilir) {
          alan.focus();
          alan.select();
          metinKoy(kod);
          alan.setSelectionRange(0, 0);
          alan.scrollTop = 0;
        } else {
          alan.value = kod;
          alan.setSelectionRange(0, 0);
        }
        hataKaldir();
        numaralariYaz();
        kaydir();
        imlecBildir();
      },
      hataGoster,
      hataKaldir,
      odaklan: () => alan.focus(),
    };
  }

  return { kur };
})();
