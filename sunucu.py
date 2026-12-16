"""
Web arayüzünün arka ucu. Ek paket gerektirmez; Python'un kendi http.server modülünü kullanır.

Çalıştırma:
    .venv\\Scripts\\python sunucu.py
Tarayıcıda http://127.0.0.1:8000 açılır.

Uç noktalar (API):
    GET  /api/ornek   -> veri setinden rastgele bir haber + referans özet
    POST /api/ozetle  -> {metin, referans, teknik, hakem} alır; özet + skorlar döndürür
    GET  /api/deney   -> sonuclar/sonuclar.csv'den teknik başına ortalamalar + bulgular
    GET  /api/yontem  -> modele giden gerçek prompt metinleri
Diğer adresler web/ klasöründeki dosyaları, /sonuclar/ ise grafik dosyalarını sunar.
"""
import json
import mimetypes
import traceback
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pandas as pd

import ayarlar
from degerlendirme import hakem_puanla, kelime_sayisi, rouge_hesapla, sikistirma_orani, sonuclari_oku
from ozetleyici import TEKNIKLER, ozetle, prompt_olustur

WEB = ayarlar.KOK / "web"
PORT = 8000


# ---------------------------------------------------------------- API işlevleri

_haberler = None


def ornek_haber():
    global _haberler
    if _haberler is None:
        df = pd.read_parquet(ayarlar.VERI / "xlsum_tr_test.parquet")
        _haberler = df[df.text.str.split().str.len().between(300, 900)]
    h = _haberler.sample(1).iloc[0]
    return {"metin": h.text, "referans": h.summary, "baslik": h.title}


def ozetle_ve_degerlendir(govde):
    metin = (govde.get("metin") or "").strip()
    referans = (govde.get("referans") or "").strip()
    teknik = govde.get("teknik")
    if teknik not in TEKNIKLER:
        raise ValueError("Geçersiz teknik.")
    if kelime_sayisi(metin) < 20:
        raise ValueError("Metin çok kısa (en az 20 kelime).")

    s = ozetle(metin, teknik)
    s["ozet_kelime"] = kelime_sayisi(s["ozet"])
    s["sikistirma"] = sikistirma_orani(s["ozet"], metin)
    if referans:
        s["rouge"] = rouge_hesapla(s["ozet"], referans)
    if govde.get("hakem"):
        s["hakem"] = hakem_puanla(metin, s["ozet"])
    return s


def deney_ozeti():
    yol = ayarlar.SONUC / "sonuclar.csv"
    if not yol.exists():
        raise FileNotFoundError("Önce deney.py çalıştırılmalı.")
    df = sonuclari_oku()
    sutun = ["rouge1", "rouge2", "rougeL", "rouge1_kok", "ozet_kelime", "sure_sn"]
    if "hakem_ort" in df:
        sutun += ["sadakat", "kapsam", "akicilik", "kisalik", "hakem_ort"]
    ort = df.groupby("teknik")[sutun].mean().reindex([t for t in TEKNIKLER if t in set(df.teknik)])
    satirlar = [{"teknik": t, **{k: round(float(v), 4) for k, v in r.items()}} for t, r in ort.iterrows()]

    # Bulgular tablodan otomatik çıkarılır; elle sayı yazılmaz.
    ad = {"zero_shot": "Zero-shot", "few_shot": "Few-shot", "yapilandirilmis": "Yapılandırılmış"}
    tr = lambda v, b=3: f"{v:.{b}f}".replace(".", ",")
    bulgular = [f"{df.id.nunique()} haber, {len(df)} özet üzerinden ortalamalar."]
    en_rouge, en_az = ort.rouge1.idxmax(), ort.rouge1.idxmin()
    bulgular.append(f"Referansa en yakın özetleri {ad[en_rouge]} üretti (ROUGE-1 {tr(ort.rouge1[en_rouge])}); "
                    f"en uzak olanı {ad[en_az]} ({tr(ort.rouge1[en_az])}).")
    bulgular.append("Ortalama özet uzunlukları: " + ", ".join(
        f"{ad[t]} {tr(ort.ozet_kelime[t], 1)}" for t in ort.index)
        + f" kelime; insan yazımı referans {tr(df.drop_duplicates('id').referans.map(kelime_sayisi).mean(), 1)} kelime.")
    artis = (ort.rouge1_kok / ort.rouge1 - 1).mean() * 100
    bulgular.append(f"F5 kökle hesaplanan ROUGE-1, düz ROUGE-1'den ortalama %{artis:.0f} yüksek: "
                    "Türkçede ekler yüzünden düz ROUGE örtüşmeyi kaçırıyor.")
    if "hakem_ort" in ort:
        bulgular.append("LLM-hakem ortalamaları: " + ", ".join(f"{ad[t]} {tr(ort.hakem_ort[t], 2)}" for t in ort.index)
                        + ".")
        en_uzun = ort.ozet_kelime.idxmax()
        if ort.hakem_ort.min() >= 4.5 and ort.kisalik[en_uzun] >= 4.5:
            bulgular.append(f"Hakem puanları 5'e yığılıyor: en uzun özetleri yazan {ad[en_uzun]} bile kısalıkta "
                            f"{tr(ort.kisalik[en_uzun], 2)} aldı. Hakem cömert; ayırt ediciliği düşük.")
    return {"satirlar": satirlar, "bulgular": bulgular}


def yontem():
    aciklama = {
        "zero_shot": "Örnek ve kural yok; modelin varsayılan davranışı.",
        "few_shot": "Doğrulama kümesinden 2 kısa haber ve insan yazımı özetleri gösterilir.",
        "yapilandirilmis": "Sistem talimatında rol, mesajda açık kurallar ve uzunluk sınırı.",
    }
    sonuc = {}
    for t in TEKNIKLER:
        sistem, kullanici = prompt_olustur(t, "{METIN}")
        metin = (f"[Sistem talimatı]\n{sistem}\n\n[Mesaj]\n" if sistem else "") + kullanici
        sonuc[t] = {"aciklama": aciklama[t], "metin": metin}
    return sonuc


# ---------------------------------------------------------------- HTTP

class Isleyici(BaseHTTPRequestHandler):
    def _json(self, veri, kod=200):
        govde = json.dumps(veri, ensure_ascii=False).encode("utf-8")
        self.send_response(kod)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(govde)))
        self.end_headers()
        self.wfile.write(govde)

    def _dosya(self, yol):
        if not yol.is_file():
            self.send_error(404)
            return
        veri = yol.read_bytes()
        tur = mimetypes.guess_type(yol.name)[0] or "application/octet-stream"
        if tur.startswith("text/"):
            tur += "; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", tur)
        self.send_header("Content-Length", str(len(veri)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(veri)

    def _guvenle(self, islev):
        try:
            self._json(islev())
        except Exception as hata:            # hatayı arayüze anlaşılır biçimde ilet
            traceback.print_exc()
            self._json({"hata": str(hata)}, 400 if isinstance(hata, (ValueError, FileNotFoundError)) else 500)

    def do_GET(self):
        yol = self.path.split("?")[0]
        if yol == "/api/ornek":
            return self._guvenle(ornek_haber)
        if yol == "/api/deney":
            return self._guvenle(deney_ozeti)
        if yol == "/api/yontem":
            return self._guvenle(yontem)
        if yol.startswith("/sonuclar/"):
            ad = yol.rsplit("/", 1)[-1]
            return self._dosya(ayarlar.SONUC / ad) if ad.endswith(".png") else self.send_error(404)
        ad = "index.html" if yol in ("/", "") else yol.lstrip("/")
        hedef = (WEB / ad).resolve()
        if WEB.resolve() not in hedef.parents:   # web/ dışına çıkmayı engelle
            return self.send_error(404)
        self._dosya(hedef)

    def do_POST(self):
        if self.path != "/api/ozetle":
            return self.send_error(404)
        uzunluk = int(self.headers.get("Content-Length", 0))
        govde = json.loads(self.rfile.read(uzunluk) or b"{}")
        self._guvenle(lambda: ozetle_ve_degerlendir(govde))

    def log_message(self, bicim, *args):     # sadece API isteklerini yaz
        if args and "/api/" in str(args[0]):
            print(f"{self.address_string()} {args[0]} -> {args[1]}")


if __name__ == "__main__":
    adres = f"http://127.0.0.1:{PORT}"
    print(f"Sunucu çalışıyor: {adres}  (durdurmak için Ctrl+C)")
    import sys
    if "--tarayicisiz" not in sys.argv:
        webbrowser.open(adres)
    ThreadingHTTPServer(("127.0.0.1", PORT), Isleyici).serve_forever()
