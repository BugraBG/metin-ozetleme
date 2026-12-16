# Tasarım yönü — Özetle

Kaynak malzeme: haber metni, mavi tükenmez kalem, fosforlu kalem. Sayfa bir editörün
masası gibi davranır: solda haber, sağda/altta özetler; referansla örtüşen kelimeler
fosforlu kalemle işaretlenir (ROUGE'un görsel karşılığı).

## Renk — 60-30-10 (yalnızca 3 renk)
| Rol | Renk | Kullanım |
|---|---|---|
| %60 baskın | `#F4F6F9` kâğıt (ve açık tonu `#FFFFFF` yazı alanları) | zemin |
| %30 ikincil | `#1C2D5A` mürekkep mavisi | tüm yazı, çizgiler, gezinme, grafik çubukları |
| %10 vurgu | `#FFD84A` fosforlu sarı | yalnızca: ana eylem butonu, örtüşen kelime işareti, tablodaki en iyi değer |

- Sarı ASLA yazı rengi veya ince çizgi olarak kullanılmaz (zemin üstünde kontrast 1,3).
  Her zaman mürekkep mavisi yazının arkasında dolgu olur (kontrast 9,6).
- Teknikler ayrı renklerle değil, mürekkebin tonlarıyla ayrılır:
  Zero-shot `#1C2D5A` (%100), Few-shot `#727D9A` (%60), Yapılandırılmış `#B3BAC9` (%30).
- Gri metin gerekiyorsa mürekkep mavisinin opaklığı düşürülür (%70), yeni renk eklenmez.

## Yazı tipleri
- Arayüz ve başlıklar: **Schibsted Grotesk** (400/600/800) — medya kökenli arayüz yazı tipi.
- Haber ve özet metni: **Newsreader** (400/600) — haber okuması için tasarlanmış serif.
- Monospace kullanılmaz. Büyük harfli küçük etiket kullanılmaz.

## Yasaklar (AI slop listesi)
Renk geçişi, gölge yığınları, buzlu cam, hap biçimli rozet yağmuru, "A · B · C" meta şeritleri,
her yerde aynı kart, emoji ikon, → okları, uydurma metrik, her bölümde aynı kayma animasyonu.
Tablo verisi tablo olarak gösterilir.
