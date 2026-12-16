# Sunum hazırlarken kullanılacak bağlam

Bu dosya, sunumu hazırlayan kişi (ve kullandığı yapay zekâ asistanı) için yazıldı.
Depodaki kod ve `sonuclar/` klasörü asıl kaynaktır; buradaki sayılar oradan alınmıştır.
**Slayta yazılan her sayı `sonuclar/tablo.csv` veya `sonuclar/karsilastirma.md` ile aynı olmalı. Sayı uydurmayın, yuvarlarken Türkçe ondalık virgül kullanın.**

## İş bölümü

- **Gökhan:** proje sunumu (`sunum/` klasörüne) + 2 sayfalık PDF rapor (`rapor/` klasörüne)
- **Buğra:** kütüphaneler / kod sunumu (`sunum/` klasörüne)

## Rapor biçimi (yönergeden, kesin kurallar)

- **En fazla 2 sayfa**, A4, 11 punto, 1,15 satır aralığı. **Ayrı kapak sayfası yok.** Teslim PDF.
- En üstte: **Rapor başlığı** (projenin tam adı) ve kimlik bilgileri: Ders: EBLG463 – Yapay Zeka ve Makine Öğrenimi ·
  Öğrenci(ler): Ad Soyad – Öğrenci Numarası · Ders Sorumlusu: Dr. Savaş Ünsal · Sunum Tarihi · Rapor Teslim Tarihi
- 5 bölüm, bu sırayla: **1. Amaç ve Problem Tanımı · 2. Veri Seti ve Yöntem · 3. Uygulama ve Bulgular** (tablo/grafik) ·
  **4. Sonuç ve Değerlendirme** (yorum, sınırlılıklar, öneriler) · **5. Kaynaklar**
- Örnek teslim bu iskeleti kullanmış: başlık bloğu, bölümlerde kalın alt başlıklar ("Veri seti:", "Yöntem ve seçim gerekçesi:"),
  bir sonuç tablosu ("Tablo 1"), yan yana grafikler ("Şekil 1 (a)(b)(c)"), maddeli sınırlılıklar, numaralı kaynakça ve
  son kaynak olarak yapay zekâ kullanım beyanı.
- Rapor için uygun görseller: Tablo 1 = yukarıdaki sonuç tablosu; Şekil 1 = `grafik_rouge.png` + `grafik_uzunluk.png`
  (2 sayfaya sığması için en fazla 2 grafik önerilir).

## Hocadan istenenler

- Ders: EBLG463 Yapay Zekâ ve Makine Öğrenimi, Dr. Savaş Ünsal. Proje: "Üretken Yapay Zekâ ile Metin Özetleme",
  yöntem: LLM / Prompt Engineering, beklenen çıktı: uzun metni özetleyen ve çıktısını değerlendiren uygulama.
- Grup 7 VakitsizAI: Buğra Gökburun (20222013249), Gökhan Çınar (20222013225).
- Teslim: **18 Aralık 2026 Cuma**. Sınıfta sunum yapılmayacak, dosyalar hocaya gönderilecek.
- Yönergedeki aşamalar: Problem tanımı, Veri seti, Yöntem (ve seçim gerekçesi), Uygulama, Sonuçlar (performans ölçütleriyle), Yorum (başarı, sınırlılıklar, iyileştirmeler).
- Yönerge: "Kullanılan dış kaynaklar ve yapay zekâ araçları belirtilmelidir." Öğrenciler yöntemi ve sonuçları açıklayabilmelidir.

## Örnek alınan teslim (başka bir grubun, aynı ders)

İki ayrı sunum hazırlamışlar, ikisi de 12 slayt:

1. **Proje sunumu:** Başlık → Problem (görselle) → Veri seti (büyük sayılarla) → Neden bu yöntem (karşılaştırmalı iki sütun) →
   Mimari ve ayarlar → Eğitim süreci (grafik) → Test sonuçları (büyük sayılar) → "Model nerede yanılıyor?" (hatalı örnekler) →
   Canlı demo arka planda nasıl çalışıyor (4 adım) → Sonuç ve değerlendirme (Başarılar / Sınırlılıklar / Öneriler) → Kaynaklar + yapay zekâ kullanımı → Teşekkürler + GitHub linki.
2. **Kütüphaneler / kod sunumu:** Proje yapısı (her dosya ne yapar) → kullanılan kütüphaneler tablosu (sürümleriyle) →
   her kütüphane için bir slayt ("Nedir?" + "Kodda nerede?" dosya ve satır numaralarıyla) → her Python dosyası için bir slayt.

Satır numaralarını kodu okuyarak doğrulayın; tahmin etmeyin.

## Bizim proje: tek cümle

Aynı dil modeli (Google Gemini 2.5 Flash) hiç eğitilmeden, yalnızca talimatı (prompt) değiştirilerek üç farklı şekilde
özet ürettirildi; 30 Türkçe haber üzerinde hangi talimatın insan yazımı özete en yakın sonucu verdiği ölçüldü.

## Anlatılacak içerik

**Veri:** XL-Sum Türkçe (BBC Türkçe haberleri + insan yazımı özetler). Test kümesinden 300–900 kelimelik 30 haber,
tohum 42 (tekrarlanabilir). Few-shot örnekleri ayrı doğrulama kümesinden alındı (veri sızıntısı olmasın diye).

**3 teknik** (gerçek prompt metinleri `ozetleyici.py` içinde ve arayüzün Yöntem sekmesinde):
- Zero-shot: yalnızca "Aşağıdaki metni özetle."
- Few-shot: önce 2 örnek haber + insan özeti gösterilir.
- Yapılandırılmış: rol ("deneyimli haber editörü") + 4 kural (1–2 cümle, en fazla 35 kelime, uydurma yok, başlık/madde yok).

**Değerlendirme:**
- ROUGE-1/2/L: insan özetiyle kelime örtüşmesi (0–1, F1).
- Türkçe uyarlaması: hazır kütüphane ç, ğ, ı, ö, ş, ü harflerini siliyordu; kendi ayırıcımızı yazdık.
  Ayrıca F5 kök: kelimenin ilk 5 harfi ("seçimde" ve "seçimler" → "seçim").
- LLM-hakem: ayrı bir Gemini çağrısı özeti haberle karşılaştırıp sadakat, kapsam, akıcılık, kısalık için 1–5 puan verir.
- Sıkıştırma oranı: özet kelime sayısı / haber kelime sayısı.

## Sonuçlar (30 haber × 3 teknik = 90 özet)

| | Zero-shot | Few-shot | Yapılandırılmış |
|---|---|---|---|
| ROUGE-1 | 0,113 | **0,251** | 0,205 |
| ROUGE-2 | 0,038 | **0,114** | 0,068 |
| ROUGE-L | 0,081 | **0,215** | 0,177 |
| ROUGE-1 (F5 kök) | 0,145 | **0,304** | 0,277 |
| Ortalama özet uzunluğu (kelime) | 126,5 | 26,7 | 24,4 |
| Hakem ortalaması (1–5) | 4,97 | 4,90 | 4,83 |

İnsan yazımı referans özet ortalama 23,2 kelime.

**Haber bazında** (`sonuclar/karsilastirma.md`): Few-shot 30 haberin 26'sında zero-shot'tan yüksek ROUGE-1 aldı;
yapılandırılmış da 26'sında. Few-shot ile yapılandırılmış arasında: 18 – 1 eşit – 11.

**Ana mesajlar:**
1. Model değişmeden, yalnızca talimat değişerek ROUGE-1 iki katından fazla arttı (0,113 → 0,251).
2. Zero-shot "özet" yerine madde madde rapor yazıyor: insan özetinin yaklaşık 5,5 katı uzunluk.
3. Örnek göstermek (few-shot), kural yazmaktan (yapılandırılmış) biraz daha etkili.
4. F5 kök ROUGE-1'i ortalama %28 artırdı: Türkçede ekler yüzünden düz ROUGE örtüşmeyi kaçırıyor.

**"Model nerede yanılıyor?"** (`sonuclar/en_kotu_ozetler.md`):
- Referansı bir alıntı cümle olan haberde ("Bizler normaliz…") doğru özetler bile ROUGE 0 aldı → ROUGE'un sınırı.
- Hakem gerçek bir uydurma bilgi yakaladı: zero-shot özeti "Leicester City" yerine "Stoke City" yazmış (sadakat 4).

**Sınırlılıklar:**
- LLM-hakem cömert: puanlar 5'e yığılıyor, teknikleri ayırt etmekte zayıf; kapsamda uzun özetleri ödüllendiriyor.
- Hakem ile özetleyici aynı model (kendi çıktısına yakın davranma riski).
- 30 haber ve her haber için tek referans özet.
- Ücretsiz API kotası ve sunucu yoğunluğu (503) deneyi yavaşlattı.

**Öneriler:** farklı bir model ile hakemlik, hakem için puanlama ölçeği örnekleri (rubrik), daha çok haber,
anlamsal benzerlik ölçütü (ör. BERTScore), uzunluğu sabitlenmiş karşılaştırma.

## Görseller

- Grafikler: `sonuclar/grafik_rouge.png`, `sonuclar/grafik_hakem.png`, `sonuclar/grafik_uzunluk.png`
- Arayüz: `sunum_malzemesi/ekran_goruntuleri/`
  - `1_giris.jpg`: haber ve ayarlar
  - `2_ozetler_zero_few.jpg`: zero-shot'ın uzun özeti ve "özet değil, rapor gibi" uyarısı, fosforlu işaretler
  - `3_ozetler_few_yapilandirilmis.jpg`: kısa özetler ve ölçütler
  - `4_deney_sonuclari.jpg`: bulgular ve tablo
  - `5_yontem.jpg`: gerçek prompt metinleri

## Görsel stil (sunum arayüzle uyumlu olsun)

Ayrıntılar `web/DESIGN.md` içinde. Kısaca **yalnızca 3 renk, 60-30-10 kuralıyla**:
- %60 zemin: `#F4F6F9` (veya beyaz)
- %30 yazı ve şekiller: mürekkep mavisi `#1C2D5A`
- %10 vurgu: fosforlu sarı `#FFD84A`. Sarı yalnızca vurgulanan sayı veya kelimenin **arkasında dolgu** olarak kullanılır, asla yazı rengi olarak kullanılmaz.
- Teknikler ayrı renklerle değil mavinin tonlarıyla gösterilir: Zero-shot `#1C2D5A`, Few-shot `#727D9A`, Yapılandırılmış `#B3BAC9`.
- Yazı tipi: başlıklar Schibsted Grotesk, metin Newsreader (yoksa: başlık Arial Black, metin Georgia).
- Kaçının: renk geçişi (gradient), gölgeler, emoji, hap biçimli etiketler, her slaytta aynı kart yığını.

## Yapay zekâ kullanım beyanı (son slayt ve rapor)

> Bu çalışmada özetleme ve değerlendirme için Google Gemini 2.5 Flash modeli kullanılmıştır. Projenin kodlarının yazılması,
> web arayüzünün tasarımı ve geliştirilmesi, deney sonuçlarının analizi ve sunum ile raporun hazırlanması süreçlerinde
> Claude (Anthropic) yapay zekâ asistanından destek alınmıştır.

## Kaynaklar

- T. Hasan vd., "XL-Sum: Large-Scale Multilingual Abstractive Summarization for 44 Languages," Findings of ACL-IJCNLP, 2021.
- C.-Y. Lin, "ROUGE: A Package for Automatic Evaluation of Summaries," Text Summarization Branches Out (ACL Workshop), 2004.
- T. Brown vd., "Language Models are Few-Shot Learners," NeurIPS, 2020. (few-shot prompting)
- L. Zheng vd., "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena," NeurIPS, 2023. (LLM-hakem ve önyargıları)
- Google Gemini API (`google-genai`), `rouge-score`, pandas, Matplotlib, Hugging Face Hub.
- GitHub: https://github.com/BugraBG/metin-ozetleme
