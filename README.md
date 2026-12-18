# Üretken Yapay Zekâ ile Metin Özetleme

EBLG463 – Yapay Zeka ve Makine Öğrenimi · Bonus Final Projesi · Grup 7 VakitsizAI
(Buğra Gökburun, Gökhan Çınar) · Ders sorumlusu: Dr. Savaş Ünsal

Uzun Türkçe haber metinlerini bir büyük dil modeli (Google Gemini) ile özetleyen ve
üretilen özetleri değerlendiren uygulama. Model eğitilmez; aynı model **üç farklı prompt
tekniğiyle** çalıştırılır ve sonuçlar karşılaştırılır (prompt engineering).

| Teknik | Açıklama |
|---|---|
| Zero-shot | Örnek vermeden yalnızca "özetle" talimatı |
| Few-shot | Doğrulama kümesinden 2 örnek haber + insan yazımı özet gösterilir |
| Yapılandırılmış | Rol ("haber editörü") + açık kurallar + 35 kelime sınırı |

**Değerlendirme:** ROUGE-1/2/L (Türkçe karakter uyumlu ayırıcı + F5 kök varyantı),
LLM-hakem puanı (sadakat, kapsam, akıcılık, kısalık; 1–5) ve sıkıştırma oranı.

**Veri:** XL-Sum Türkçe (BBC Türkçe haberleri + insan yazımı özetler). Test kümesinden
300–900 kelimelik 30 haber (tohum = 42). Few-shot örnekleri ayrı doğrulama kümesinden alınır.

## Teslim belgeleri

| Belge | Dosya |
|---|---|
| Proje raporu (2 sayfa, PDF) | [`rapor/proje_raporu.pdf`](rapor/proje_raporu.pdf) |
| Proje sunumu | [`sunum/proje_sunumu.pptx`](sunum/proje_sunumu.pptx) |
| Kod sunumu | [`sunum/kod_sunumu.pptx`](sunum/kod_sunumu.pptx) |

## Kurulum

```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python veri_indir.py          # XL-Sum Türkçe -> veri/
copy .env.example .env                      # .env içine kendi Gemini API anahtarınızı yazın
```

Gemini API anahtarı ücretsiz alınabilir: https://aistudio.google.com → "Get API key"

## Çalıştırma

```bash
.venv\Scripts\python deney.py --n 30        # 90 özet üret + değerlendir -> sonuclar/sonuclar.csv
.venv\Scripts\python analiz.py              # tablo + grafikler -> sonuclar/
.venv\Scripts\python sunucu.py              # web arayüzü -> http://127.0.0.1:8000
```

`sonuclar/` klasöründe hazır deney sonuçları bulunur; arayüzü ve analizi denemek için
deneyi yeniden çalıştırmak gerekmez (özetle sekmesi için API anahtarı gerekir).

## Dosyalar

| Dosya | Görev |
|---|---|
| `ayarlar.py` | Ortak ayarlar; API anahtarını `.env` dosyasından okur |
| `ozetleyici.py` | Gemini bağlantısı ve 3 prompt tekniği |
| `degerlendirme.py` | ROUGE (Türkçe ayırıcı, F5 kök), LLM-hakem, sıkıştırma oranı |
| `deney.py` | Toplu deney; kesilirse kaldığı yerden devam eder |
| `analiz.py` | Sonuç tablosu ve grafikler |
| `sunucu.py` | Web arayüzünün arka ucu (yalnızca Python standart kütüphanesi) |
| `veri_indir.py` | Veri setini indirir |
| `web/index.html` | Web arayüzü |
| `web/DESIGN.md` | Arayüz tasarım kuralları (renk ve yazı tipi kararları) |
| `sonuclar/` | Deney çıktıları: CSV, tablo, grafikler |

## Kaynaklar

- T. Hasan vd., "XL-Sum: Large-Scale Multilingual Abstractive Summarization for 44 Languages," Findings of ACL-IJCNLP, 2021. Veri: huggingface.co/datasets/csebuetnlp/xlsum (CC BY-NC-SA 4.0)
- C.-Y. Lin, "ROUGE: A Package for Automatic Evaluation of Summaries," ACL Workshop, 2004. Kütüphane: `rouge-score`
- Google Gemini API (`google-genai`), pandas, Matplotlib, Hugging Face Hub
- Yazı tipleri: Schibsted Grotesk, Newsreader (Google Fonts, SIL Open Font License)
- **Yapay zekâ kullanımı:** Kodun yazılması, web arayüzünün tasarımı ve geliştirilmesi süreçlerinde Claude (Anthropic) kodlama asistanı olarak kullanılmıştır.
