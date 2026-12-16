"""
Özetleyici: Gemini'ye bağlanır ve 3 farklı prompt tekniğiyle özet üretir.

Projenin "Yöntem" kısmı burasıdır. Model eğitilmez; aynı model farklı
talimatlarla (prompt) çalıştırılır ve sonuçlar karşılaştırılır.
Buna "prompt engineering" denir.

Teknikler:
  1. zero_shot      -> Hiç örnek vermeden sadece "özetle" demek.
  2. few_shot       -> Önce 2 örnek (haber + insan yazımı özet) göstermek,
                       model istenen üslubu örneklerden çıkarır.
  3. yapilandirilmis -> Modele bir rol, açık kurallar ve uzunluk sınırı vermek.
"""
import time

import pandas as pd
from google import genai
from google.genai import errors, types

import ayarlar

# ---------------------------------------------------------------- Gemini bağlantısı

_istemci = None


def istemci():
    """Gemini istemcisini bir kez oluşturur, sonra aynısını kullanır."""
    global _istemci
    if _istemci is None:
        if not ayarlar.GEMINI_API_KEY:
            raise RuntimeError(".env dosyasında GEMINI_API_KEY yok.")
        _istemci = genai.Client(api_key=ayarlar.GEMINI_API_KEY)
    return _istemci


def gemini_cagir(model, icerik, sistem=None, sicaklik=0.2, json_semasi=None, deneme=5):
    """
    Gemini'ye tek bir istek atar ve cevabı döndürür.

    sicaklik (temperature): 0'a yakın = daha tutarlı/tekrarlanabilir cevap.
    json_semasi: verilirse model cevabı bu yapıda JSON olarak döner (hakem için).
    Sınır aşımı (429) veya sunucu hatasında bekleyip tekrar dener.
    """
    ayar = types.GenerateContentConfig(
        system_instruction=sistem,
        temperature=sicaklik,
        response_mime_type="application/json" if json_semasi else None,
        response_schema=json_semasi,
    )
    bekleme = 20
    for i in range(deneme):
        try:
            cevap = istemci().models.generate_content(model=model, contents=icerik, config=ayar)
            return cevap
        except errors.APIError as hata:
            # 429 = çok fazla istek, 5xx = sunucu tarafı geçici hata
            if hata.code == 429 or (hata.code and hata.code >= 500):
                print(f"  ! API {hata.code}, {bekleme} sn bekleyip tekrar deneniyor ({i + 1}/{deneme})")
                time.sleep(bekleme)
                bekleme *= 2
                continue
            raise
    raise RuntimeError("Gemini birkaç denemede de cevap vermedi.")


# ---------------------------------------------------------------- Prompt teknikleri

TEKNIKLER = {
    "zero_shot": "Zero-shot (örneksiz)",
    "few_shot": "Few-shot (2 örnekli)",
    "yapilandirilmis": "Yapılandırılmış (rol + kurallar)",
}


def _few_shot_ornekleri(adet=2):
    """
    Few-shot örneklerini DOĞRULAMA kümesinden alır.
    Test kümesinden almıyoruz; yoksa model değerlendirildiği haberi
    önceden görmüş olurdu (veri sızıntısı).
    Kısa haberler seçilir ki prompt gereksiz uzamasın.
    """
    df = pd.read_parquet(ayarlar.VERI / "xlsum_tr_validation.parquet")
    df = df[df.text.str.split().str.len().between(120, 220)]
    return df.sample(adet, random_state=ayarlar.RASTGELE_TOHUM)[["text", "summary"]].to_dict("records")


_ORNEKLER = None


def prompt_olustur(teknik, metin):
    """Seçilen tekniğe göre (sistem talimatı, kullanıcı mesajı) çifti döndürür."""
    global _ORNEKLER

    if teknik == "zero_shot":
        return None, f"Aşağıdaki metni özetle.\n\nMetin:\n{metin}"

    if teknik == "few_shot":
        if _ORNEKLER is None:
            _ORNEKLER = _few_shot_ornekleri()
        parcalar = ["Aşağıda haber metinleri ve özetleri var. Son metni de aynı şekilde özetle.\n"]
        for i, o in enumerate(_ORNEKLER, 1):
            parcalar.append(f"### Örnek {i}\nMetin:\n{o['text']}\nÖzet:\n{o['summary']}\n")
        parcalar.append(f"### Özetlenecek metin\nMetin:\n{metin}\nÖzet:")
        return None, "\n".join(parcalar)

    if teknik == "yapilandirilmis":
        sistem = (
            "Sen deneyimli bir haber editörüsün. Görevin, verilen Türkçe haberi "
            "okuyucuya tek bakışta anlatan kısa bir özet yazmak."
        )
        kullanici = (
            "Kurallar:\n"
            "1. Özet 1 veya 2 cümle olsun, toplam en fazla 35 kelime.\n"
            "2. Haberin ana olayını ver: kim, ne yaptı/ne oldu, nerede, ne zaman.\n"
            "3. Sadece metinde geçen bilgileri kullan; tahmin, yorum veya dış bilgi ekleme.\n"
            "4. Başlık, madde işareti, tırnak veya 'Bu haberde...' gibi giriş kullanma; "
            "doğrudan özet cümlesini yaz.\n\n"
            f"Haber:\n{metin}"
        )
        return sistem, kullanici

    raise ValueError(f"Bilinmeyen teknik: {teknik}")


def temizle(ozet):
    """
    Model bazen few-shot örneklerindeki kalıbı taklit edip özetin başına "Özet:" yazıyor.
    Bu etiket özetin parçası değil; ROUGE'u ve uzunluğu bozmasın diye silinir.
    """
    ozet = (ozet or "").strip()
    for on_ek in ("Özet:", "ÖZET:", "**Özet:**"):
        if ozet.startswith(on_ek):
            ozet = ozet[len(on_ek):].strip()
    return ozet


def ozetle(metin, teknik, model=None):
    """
    Metni verilen teknikle özetler.
    Dönen sözlük: özet + süre + kullanılan token sayıları (maliyet/verimlilik için).
    """
    model = model or ayarlar.OZET_MODELI
    sistem, kullanici = prompt_olustur(teknik, metin)
    baslangic = time.perf_counter()
    cevap = gemini_cagir(model, kullanici, sistem=sistem)
    sure = time.perf_counter() - baslangic

    kullanim = cevap.usage_metadata
    return {
        "ozet": temizle(cevap.text),
        "sure_sn": round(sure, 2),
        "giris_token": getattr(kullanim, "prompt_token_count", None),
        "cikti_token": getattr(kullanim, "candidates_token_count", None),
    }
