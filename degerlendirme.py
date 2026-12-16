"""
Değerlendirme: Üretilen özetin ne kadar iyi olduğunu ölçer.

Üç ölçüt kullanıyoruz:

1. ROUGE (otomatik, referansa dayalı)
   Model özeti ile insanın yazdığı referans özet arasındaki kelime örtüşmesi.
   - ROUGE-1: ortak tek kelimeler
   - ROUGE-2: ortak ardışık kelime ikilileri
   - ROUGE-L: en uzun ortak kelime dizisi (sıra önemli)
   F1 değeri 0 ile 1 arasındadır, yüksek olan daha iyidir.

   Türkçe sorunu: Türkçe eklemeli bir dil. "seçimde" ile "seçimler" farklı kelime
   sayılır ve aynı anlam olsa bile örtüşme kaçar. Bu yüzden ROUGE-1'i bir de
   "F5 kökü" ile hesaplıyoruz: her kelimenin ilk 5 harfi alınır
   ("seçimde" -> "seçim", "seçimler" -> "seçim"). Türkçe bilgi erişiminde bilinen
   basit bir yöntemdir.

2. LLM-hakem (referanssız, anlama dayalı)
   Başka bir model çağrısı özeti orijinal metne bakarak 1-5 arası puanlar:
   sadakat (uydurma bilgi var mı), kapsam, akıcılık, kısalık.

3. Sıkıştırma oranı
   Özet kelime sayısı / metin kelime sayısı. Özetin ne kadar kısa olduğunu gösterir.
"""
import re

import pandas as pd
from pydantic import BaseModel, Field
from rouge_score import rouge_scorer

import ayarlar
from ozetleyici import gemini_cagir, temizle

# ---------------------------------------------------------------- Türkçe için kelime ayırma


def turkce_kucult(metin):
    """Türkçeye uygun küçük harf: 'I' -> 'ı', 'İ' -> 'i' (Python'un lower()'ı bunu yanlış yapar)."""
    return metin.replace("I", "ı").replace("İ", "i").lower()


class TurkceTokenlestirici:
    """
    rouge-score kütüphanesinin varsayılan ayırıcısı sadece a-z harflerini tanır;
    ç, ğ, ı, ö, ş, ü harflerini silip kelimeleri bozar. Bu sınıf onun yerine geçer.
    kok_uzunlugu verilirse her kelimeyi o kadar harfe kısaltır (F5 kökü).
    """

    def __init__(self, kok_uzunlugu=None):
        self.kok_uzunlugu = kok_uzunlugu

    def tokenize(self, metin):
        kelimeler = re.findall(r"\w+", turkce_kucult(metin))
        if self.kok_uzunlugu:
            kelimeler = [k[: self.kok_uzunlugu] for k in kelimeler]
        return kelimeler


_ham_puanlayici = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], tokenizer=TurkceTokenlestirici())
_kok_puanlayici = rouge_scorer.RougeScorer(["rouge1"], tokenizer=TurkceTokenlestirici(kok_uzunlugu=5))


def rouge_hesapla(ozet, referans):
    """ROUGE F1 değerlerini döndürür."""
    ham = _ham_puanlayici.score(referans, ozet)
    kok = _kok_puanlayici.score(referans, ozet)
    return {
        "rouge1": round(ham["rouge1"].fmeasure, 4),
        "rouge2": round(ham["rouge2"].fmeasure, 4),
        "rougeL": round(ham["rougeL"].fmeasure, 4),
        "rouge1_kok": round(kok["rouge1"].fmeasure, 4),
    }


def kelime_sayisi(metin):
    return len(re.findall(r"\w+", metin))


def sikistirma_orani(ozet, metin):
    return round(kelime_sayisi(ozet) / max(kelime_sayisi(metin), 1), 4)


# ---------------------------------------------------------------- LLM-hakem


class HakemPuani(BaseModel):
    """Hakemin döndürmek zorunda olduğu JSON yapısı."""
    sadakat: int = Field(description="1-5: Özetteki her bilgi metinde var mı? Uydurma = düşük puan.")
    kapsam: int = Field(description="1-5: Haberin ana olayı ve en önemli bilgileri özette var mı?")
    akicilik: int = Field(description="1-5: Dil doğru, akıcı ve doğal Türkçe mi?")
    kisalik: int = Field(description="1-5: Gereksiz tekrar ve ayrıntı olmadan kısa mı?")
    gerekce: str = Field(description="Puanların tek cümlelik gerekçesi.")


HAKEM_SISTEM = (
    "Sen tarafsız bir özet değerlendirme uzmanısın. Sana bir haber metni ve bu metnin "
    "bir özeti verilecek. Özeti yalnızca metne göre, her ölçüt için 1 (çok kötü) ile "
    "5 (mükemmel) arasında tam sayı ile puanla. Özetin uzunluğuna veya üslubuna göre "
    "değil, ölçütlerin tanımına göre puan ver."
)


def hakem_puanla(metin, ozet, model=None):
    """Özeti LLM-hakeme puanlatır; puanlar ve ortalama ile bir sözlük döndürür."""
    model = model or ayarlar.HAKEM_MODELI
    icerik = f"### Haber metni\n{metin}\n\n### Özet\n{ozet}"
    # Hakem için sıcaklık 0: aynı özete her seferinde aynı puanı versin.
    cevap = gemini_cagir(model, icerik, sistem=HAKEM_SISTEM, sicaklik=0.0, json_semasi=HakemPuani)
    puan = cevap.parsed or HakemPuani.model_validate_json(cevap.text)
    sonuc = puan.model_dump()
    for k in ("sadakat", "kapsam", "akicilik", "kisalik"):
        sonuc[k] = min(max(int(sonuc[k]), 1), 5)   # 1-5 dışına çıkarsa sınırla
    sonuc["hakem_ort"] = round((sonuc["sadakat"] + sonuc["kapsam"] + sonuc["akicilik"] + sonuc["kisalik"]) / 4, 2)
    return sonuc


# ---------------------------------------------------------------- deney sonuçlarını okuma


def sonuclari_oku():
    """
    sonuclar/sonuclar.csv dosyasını okur ve analize hazırlar.
    Temizleme kuralı (baştaki "Özet:" etiketini silme) deney sırasında eklendi; eski satırlar
    da aynı kurala tabi olsun diye özetler burada temizlenir ve ROUGE / uzunluk yeniden hesaplanır.
    analiz.py ve sunucu.py aynı sayıları göstersin diye ikisi de bu işlevi kullanır.
    """
    df = pd.read_csv(ayarlar.SONUC / "sonuclar.csv", dtype={"id": str})
    df["ozet"] = df["ozet"].fillna("").map(temizle)
    rouge = df.apply(lambda r: rouge_hesapla(r.ozet, r.referans), axis=1, result_type="expand")
    df[list(rouge.columns)] = rouge
    df["ozet_kelime"] = df["ozet"].map(kelime_sayisi)
    df["sikistirma"] = df["ozet_kelime"] / df["metin_kelime"]
    return df
