"""
Deney: Test kümesinden N haber seçer, her haberi 3 teknikle özetler,
her özeti ROUGE + LLM-hakem + sıkıştırma oranı ile değerlendirir.

Çalıştırma:
    .venv\\Scripts\\python deney.py --n 30

Yarıda kesilirse (kota dolarsa vb.) tekrar çalıştırın: biten satırları atlar,
kaldığı yerden devam eder. Sonuçlar sonuclar/sonuclar.csv dosyasına yazılır.
"""
import argparse
import time

import pandas as pd

import ayarlar
from degerlendirme import hakem_puanla, rouge_hesapla, sikistirma_orani
from ozetleyici import TEKNIKLER, ozetle

SONUC_DOSYASI = ayarlar.SONUC / "sonuclar.csv"


def haber_sec(n):
    """
    Test kümesinden n haber seçer.
    "Uzun metin" hedefine uygun olsun diye 300-900 kelimelik haberler alınır.
    Tohum sabit olduğu için her çalıştırmada aynı haberler seçilir.
    """
    df = pd.read_parquet(ayarlar.VERI / "xlsum_tr_test.parquet")
    uzunluk = df.text.str.split().str.len()
    df = df[uzunluk.between(300, 900)]
    return df.sample(n, random_state=ayarlar.RASTGELE_TOHUM).reset_index(drop=True)


def onceki_sonuclar():
    if SONUC_DOSYASI.exists():
        return pd.read_csv(SONUC_DOSYASI, dtype={"id": str})
    return pd.DataFrame()


def kaydet(satirlar):
    pd.DataFrame(satirlar).to_csv(SONUC_DOSYASI, index=False, encoding="utf-8-sig")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=30, help="Kaç haber kullanılsın")
    ap.add_argument("--hakemsiz", action="store_true", help="LLM-hakem puanlamasını atla")
    args = ap.parse_args()

    haberler = haber_sec(args.n)
    eski = onceki_sonuclar()
    yapilanlar = set(zip(eski["id"], eski["teknik"])) if not eski.empty else set()
    satirlar = eski.to_dict("records") if not eski.empty else []

    toplam = len(haberler) * len(TEKNIKLER)
    sira = 0
    print(f"Model: {ayarlar.OZET_MODELI} | Hakem: {ayarlar.HAKEM_MODELI} | {len(haberler)} haber x {len(TEKNIKLER)} teknik")

    for _, haber in haberler.iterrows():
        for teknik in TEKNIKLER:
            sira += 1
            if (str(haber.id), teknik) in yapilanlar:
                continue
            print(f"[{sira}/{toplam}] {haber.id} - {teknik}")

            sonuc = ozetle(haber.text, teknik)
            time.sleep(ayarlar.ISTEK_ARASI_BEKLEME)

            satir = {
                "id": str(haber.id),
                "teknik": teknik,
                "baslik": haber.title,
                "metin_kelime": len(haber.text.split()),
                "referans": haber.summary,
                **sonuc,
                **rouge_hesapla(sonuc["ozet"], haber.summary),
                "sikistirma": sikistirma_orani(sonuc["ozet"], haber.text),
            }
            # Referans özetin de ROUGE'u "referansa göre" anlamsız olur; ama
            # sıkıştırma oranını karşılaştırma için saklıyoruz.
            satir["referans_sikistirma"] = sikistirma_orani(haber.summary, haber.text)

            if not args.hakemsiz:
                satir.update(hakem_puanla(haber.text, sonuc["ozet"]))
                time.sleep(ayarlar.ISTEK_ARASI_BEKLEME)

            satirlar.append(satir)
            kaydet(satirlar)   # her adımda kaydet: kesinti olursa iş kaybolmasın

    print(f"\nBitti. {len(satirlar)} satır -> {SONUC_DOSYASI}")
    print("Tablo ve grafikler için: .venv\\Scripts\\python analiz.py")


if __name__ == "__main__":
    main()
