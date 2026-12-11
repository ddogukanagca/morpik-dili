// Python'u tarayıcıya bağlar: Pyodide'i yükler, Morpik dilinin Python dosyalarını içine koyar
// ve kodu çalıştırır. Ekranı bilmez: sonucu veri olarak döndürür.
const Calistirici = (function () {
  let calistirPython = null;
  let sorSarmala = null;
  const durum = { bekleyebilir: false };

  function betikYukle(adres) {
    return new Promise((tamam, hata) => {
      const betik = document.createElement("script");
      betik.src = adres;
      betik.onload = tamam;
      betik.onerror = () => hata(new Error(adres + " yüklenemedi"));
      document.head.appendChild(betik);
    });
  }

  async function hazirla() {
    await betikYukle(AYARLAR.PYODIDE_ADRESI + "pyodide.js");
    const pyodide = await loadPyodide({ indexURL: AYARLAR.PYODIDE_ADRESI });

    // Morpik dosyalarını Pyodide'in kendi dosya sistemine kopyala: /morpik/morpik.py, /morpik/dil/...
    pyodide.FS.mkdirTree("/morpik/dil");
    await Promise.all(
      AYARLAR.PYTHON_DOSYALARI.map(async (yol) => {
        const cevap = await fetch(yol, { cache: "no-cache" });
        if (!cevap.ok) throw new Error(yol + " yüklenemedi");
        pyodide.FS.writeFile("/morpik/" + yol, await cevap.text());
      }),
    );
    pyodide.runPython("import sys\nsys.path.insert(0, '/morpik')");
    calistirPython = pyodide.pyimport("morpik").calistir;

    // Python, JavaScript'in cevabını (Promise) beklerken sayfa kilitlenmesin diye
    // "run_sync" kullanılır. Bunu her tarayıcı bilmez; bilmiyorsa soru penceresine dönülür.
    sorSarmala = pyodide.runPython(`
from pyodide.ffi import run_sync, can_run_sync

def sor_sarmala(js_sor):
    def sor(soru):
        return run_sync(js_sor(soru))
    return sor

def bekleyebilir_mi():
    return can_run_sync()

sor_sarmala`);
    try {
      const deneme = pyodide.globals.get("bekleyebilir_mi");
      durum.bekleyebilir = (await deneme.callPromising()) === true;
      deneme.destroy();
    } catch {
      durum.bekleyebilir = false;
    }
  }

  // yaz(metin): her çıktı satırında çağrılır.
  // sor(soru): bekleyebiliyorsak Promise, yoksa doğrudan cevap döndürür; iptalde null.
  // Sonuç: { cikti: [...], hata: null ya da { satir, mesaj } }
  async function calistir(kod, { yaz, sor }) {
    let sonucPython;
    if (durum.bekleyebilir) {
      const pythonSor = sorSarmala(sor);
      try {
        sonucPython = await calistirPython.callPromisingKwargs(kod, { yaz, sor: pythonSor });
      } finally {
        pythonSor.destroy();
      }
    } else {
      sonucPython = calistirPython.callKwargs(kod, { yaz, sor });
    }
    const sonuc = sonucPython.toJs({ dict_converter: Object.fromEntries });
    sonucPython.destroy();
    return { cikti: sonuc.cikti, hata: sonuc.hata || null };
  }

  return {
    hazirla,
    calistir,
    get soruBekleyebilir() {
      return durum.bekleyebilir;
    },
  };
})();
