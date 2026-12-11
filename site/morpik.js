// Morpik: Morpik dilinin maskotu.
// Ortak morpik.js'in bu projeye ait kopyası: temel şekil, renkler, yürü / düşün / tara aynı.
// Sinirli ve rahat hâller, kızarma, titreme ve duman yalnız bu projede var.
//
// Kullanım:
//   const m = Morpik.ekle(kapsayiciEleman, olcek, { kizarmaSuresi, rahatSuresi });
//   m.dusun()  m.tara()  m.sinirlen()  m.rahatla()  m.normal()
// Boştayken dokununca sırayla yürür, düşünür, tarar, sinirlenir, rahatlar.
(function () {
  const TEMEL = [
    "...OO......OO...", "...O#O....O#O...", "...O#OOOOOO#O...", "...OHH######O...",
    "..OH#########O..", "..O#WPP##WPP#O..", ".O##PPP##PPP##O.", "O#O#PPP##PPP#O#O",
    "O#O##M####M##O#O", "OOODD#MMMM#DDOOO", "..ODDDDDDDDDDO..", "..ODODO..ODODO..",
    "..OOOOO..OOOOO.."];
  const degis = (o) => { const r = TEMEL.slice(); for (const k in o) r[k] = o[k]; return r; };
  const ADIM = degis({ 11: ".ODODO....ODODO.", 12: ".OOOOO....OOOOO." });
  const KIRP = degis({ 5: "..O##########O..", 7: "O#O##########O#O" });
  const DUSUN = degis({ 5: "..O#WPP##WPP#O..", 6: ".O##WWW##WWW##O.", 7: "O#O#WWW##WWW#O#O",
    8: "O#O##########O#O", 9: "OOODD##MM##DDOOO" });
  const SINIRLI = degis({ 4: "..OOO######OOO..", 5: "..O##OO##OO##O..", 6: ".O##WPP##WPP##O.",
    8: "O#O###MMMM###O#O", 9: "OOODDM####MDDOOO" });
  const RAHAT = degis({ 5: "..O##########O..", 6: ".O##PPP##PPP##O.", 7: "O#O#P#P##P#P#O#O" });
  const RENK = { O: "#2A1240", "#": "#8A4FD6", H: "#B98AF0", D: "#6A35A8", W: "#FFFFFF", P: "#1A0E2B", M: "#1A0E2B" };
  const TARA = Object.assign({}, RENK, { W: "#BFE6FF", P: "#2E9BFF" });
  const KIZIL = "#E0455F";

  const ns = "http://www.w3.org/2000/svg";
  const yap = (ust, ad, oz) => { const e = document.createElementNS(ns, ad); for (const k in oz) e.setAttribute(k, oz[k]); ust.appendChild(e); return e; };
  const rgb = (renk) => [1, 3, 5].map((i) => parseInt(renk.slice(i, i + 2), 16));
  function karistir(a, b, t) {
    const x = rgb(a), y = rgb(b);
    return "rgb(" + x.map((v, i) => Math.round(v + (y[i] - v) * t)).join(",") + ")";
  }
  const yumusat = (t) => t * t * (3 - 2 * t);

  function ekle(kap, olcek = 3, secenek = {}) {
    const ayar = Object.assign({ kizarmaSuresi: 2000, rahatSuresi: 2500 }, secenek);
    const svg = yap(kap, "svg", { viewBox: "0 0 16 13", width: 16 * olcek, height: 13 * olcek,
      role: "button", "aria-label": "Morpik, dokun", tabindex: "0" });
    svg.style.cssText = "overflow:visible;cursor:pointer;flex:none";
    svg.setAttribute("data-morpik", "");
    if (!document.getElementById("morpik-stil")) {
      const st = document.createElement("style");
      st.id = "morpik-stil";
      st.textContent = "[data-morpik]:focus:not(:focus-visible){outline:none}";
      document.head.appendChild(st);
    }
    const isin = yap(svg, "polygon", { fill: "#4DB3FF", opacity: 0 });
    const cizgi = yap(svg, "line", { x1: -3, x2: 19, stroke: "#7FD0FF", "stroke-width": 0.25, opacity: 0 });
    const duman = yap(svg, "g", { opacity: 0 });
    const puflar = [];
    for (const taraf of [-1, 1]) {
      for (let i = 0; i < 3; i++) puflar.push({ taraf, faz: i / 3, e: yap(duman, "circle", { r: 0.6, style: "fill: var(--duman, #E6E7EE)" }) });
    }
    const govde = yap(svg, "g", { "shape-rendering": "crispEdges" });
    const balon = yap(svg, "g", { opacity: 0 });
    yap(balon, "circle", { cx: 15.5, cy: 1.5, r: 0.5, fill: "#E6E7EE" });
    yap(balon, "ellipse", { cx: 20.5, cy: -1.5, rx: 4.2, ry: 2, fill: "#E6E7EE" });
    const noktalar = [19, 20.5, 22].map((x) => yap(balon, "circle", { cx: x, cy: -1.5, r: 0.45, fill: "#5B2A86" }));

    // ---------- çizim ve kızarma ----------

    let simdiki = { satirlar: TEMEL, renk: RENK, yukari: 0 };
    let kizarma = 0, kizarmaHedef = 0, kizarmaKare = 0, titreme = 0;

    function boya() {
      const { satirlar, renk, yukari } = simdiki;
      const oran = yumusat(kizarma);
      govde.innerHTML = "";
      govde.setAttribute("transform", `translate(${titreme} ${-yukari})`);
      satirlar.forEach((s, y) => [...s].forEach((c, x) => {
        let r = renk[c];
        if (!r) return;
        // yalnız mor gövde (# ve H) kızarır; kafanın tepesi en çok, aşağı indikçe az
        if (oran > 0 && (c === "#" || c === "H")) r = karistir(r, KIZIL, oran * 0.85 * Math.max(0, 1 - y / 12));
        yap(govde, "rect", { x, y, width: 1.02, height: 1.02, fill: r });
      }));
    }

    function ciz(satirlar, renk, yukari = 0) {
      simdiki = { satirlar, renk, yukari };
      boya();
    }

    // Yüz hemen değişir; kızarma ise kizarmaSuresi boyunca yavaş yavaş gelir ya da gider.
    function kizar(hedef) {
      kizarmaHedef = hedef;
      if (kizarmaKare || kizarma === hedef) return;
      let onceki = performance.now();
      const adim = (simdi) => {
        const pay = (simdi - onceki) / ayar.kizarmaSuresi;
        onceki = simdi;
        kizarma = kizarma < kizarmaHedef ? Math.min(kizarmaHedef, kizarma + pay) : Math.max(kizarmaHedef, kizarma - pay);
        boya();
        kizarmaKare = kizarma === kizarmaHedef ? 0 : requestAnimationFrame(adim);
      };
      kizarmaKare = requestAnimationFrame(adim);
    }

    // ---------- hareketler ----------

    let zaman = [], kare = 0, mod = "normal", sira = 0;

    function temizle() {
      zaman.forEach((t) => { clearInterval(t); clearTimeout(t); });
      zaman = [];
      cancelAnimationFrame(kare);
      titreme = 0;
      for (const e of [balon, isin, cizgi, duman]) e.setAttribute("opacity", 0);
    }

    function bosta() {
      mod = "normal";
      ciz(TEMEL, RENK);
      zaman.push(setInterval(() => { ciz(KIRP, RENK); zaman.push(setTimeout(() => ciz(TEMEL, RENK), 150)); }, 3500));
    }

    function yuru() {
      let f = 0, n = 0;
      zaman.push(setInterval(() => {
        f ^= 1; ciz(f ? ADIM : TEMEL, RENK, f ? 0.3 : 0);
        if (++n > 16) { temizle(); bosta(); }
      }, 150));
    }

    // surekli: kod yazılırken / çalışırken başka bir hâle geçilene kadar sürer
    function dusunmeyeBasla(surekli) {
      ciz(DUSUN, RENK); balon.setAttribute("opacity", 1);
      let i = 0, n = 0;
      zaman.push(setInterval(() => {
        i = (i + 1) % 4; noktalar.forEach((d, k) => d.setAttribute("opacity", k < i ? 1 : 0.25));
        if (!surekli && ++n > 8) { temizle(); bosta(); }
      }, 380));
    }

    function taramayaBasla(surekli) {
      ciz(TEMEL, TARA);
      let bas = performance.now();
      const sure = 1800, ust = 13.5, alt = 22;
      function adim(simdi) {
        let t = Math.min(1, (simdi - bas) / sure);
        if (t >= 1 && surekli) { bas = simdi; t = 0; }
        const y = t < 0.5 ? ust + (alt - ust) * t * 2 : alt - (alt - ust) * (t - 0.5) * 2;
        isin.setAttribute("points", `4,6.5 12,6.5 18,${y} -2,${y}`);
        isin.setAttribute("opacity", 0.13);
        cizgi.setAttribute("y1", y); cizgi.setAttribute("y2", y); cizgi.setAttribute("opacity", 0.5);
        if (t < 1) kare = requestAnimationFrame(adim); else { temizle(); bosta(); }
      }
      kare = requestAnimationFrame(adim);
    }

    // sinirli: iki yana titrer, iki yanından soluk duman çıkar
    function sinirHareketi() {
      duman.setAttribute("opacity", 1);
      let yon = 1, faz = 0;
      const dumanCiz = () => puflar.forEach((p) => {
        const t = (faz + p.faz) % 1;
        p.e.setAttribute("cx", p.taraf < 0 ? 1.5 - t * 2.5 : 14.5 + t * 2.5);
        p.e.setAttribute("cy", 4.5 - t * 4);
        p.e.setAttribute("r", 0.45 + t * 0.7);
        p.e.setAttribute("opacity", (1 - t) * 0.8);
      });
      dumanCiz();
      zaman.push(setInterval(() => { yon = -yon; titreme = 0.2 * yon; boya(); }, 70));
      zaman.push(setInterval(() => { faz = (faz + 0.035) % 1; dumanCiz(); }, 50));
    }

    // dokununca: kısa sinirlenme ve rahatlama; sonra normale döner, kızarma yavaşça gider
    function kisaSinir() {
      ciz(SINIRLI, RENK); kizar(1); sinirHareketi();
      zaman.push(setTimeout(() => { temizle(); kizar(0); bosta(); }, ayar.rahatSuresi));
    }
    function kisaRahat() {
      ciz(RAHAT, RENK);
      zaman.push(setTimeout(() => { temizle(); bosta(); }, ayar.rahatSuresi));
    }

    const oyunlar = [yuru, () => dusunmeyeBasla(false), () => taramayaBasla(false), kisaSinir, kisaRahat];
    function dokun() {
      if (mod !== "normal") return;
      temizle(); mod = "oyun";
      oyunlar[sira](); sira = (sira + 1) % oyunlar.length;
    }
    svg.addEventListener("click", dokun);
    svg.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); dokun(); } });
    bosta();

    function gec(yeniMod, kur) {
      temizle();
      mod = yeniMod;
      kur();
    }

    const morpik = {
      dusun() {
        if (mod === "dusun") return;
        gec("dusun", () => { kizar(0); dusunmeyeBasla(true); });
      },
      tara() {
        gec("tara", () => { kizar(0); taramayaBasla(true); });
      },
      sinirlen() {
        gec("sinirli", () => { ciz(SINIRLI, RENK); kizar(1); sinirHareketi(); });
      },
      rahatla() {
        gec("rahat", () => { kizar(0); ciz(RAHAT, RENK); zaman.push(setTimeout(morpik.normal, ayar.rahatSuresi)); });
      },
      normal() {
        temizle();
        kizar(0);
        bosta();
      },
    };
    return morpik;
  }

  window.Morpik = { ekle };
})();
