# Yapılacaklar: EBLG463 Metin Özetleme (Grup 7 VakitsizAI)

**Son teslim: 18 Aralık 2026 Cuma.** Hocaya gidecekler: sunum + PDF rapor + kod (GitHub linki).
GitHub'da bu dosyadaki kutular tıklanarak işaretlenebilir.

## 1. Kod ve deney (Buğra)
- [x] Proje klasörü, sanal ortam, paketler
- [x] Veri seti: XL-Sum Türkçe (test + doğrulama)
- [x] 3 prompt tekniği: zero-shot, few-shot, yapılandırılmış
- [x] Değerlendirme: Türkçe ROUGE + F5 kök, LLM-hakem, sıkıştırma oranı
- [x] Web arayüzü (3 renk, Schibsted Grotesk + Newsreader)
- [x] GitHub deposu ve ilk yükleme
- [x] Deneyin tamamlanması (30 haber × 3 teknik = 90 özet)
- [x] `analiz.py`: son tablo ve grafikler
- [x] "En kötü özetler" analizi (örnek ödevdeki "Model nerede yanılıyor?" slaytının karşılığı)
- [x] Deney sonuçlarını depoya gönderme

## 2. Ekip
- [x] Gökhan'ı depoya collaborator olarak ekleme (Settings → Collaborators)
- [ ] Gökhan'ın daveti kabul edip depoyu çekmesi ve arayüzü çalıştırması

## 3. Sunum malzemesi (Buğra → `sunum_malzemesi/`)
- [x] `SUNUM_ICIN.md`: Gökhan'ın Claude'u için bağlam (örnek ödevin yapısı, sonuçlar, sınırlılıklar, stil, yapay zekâ beyanı)
- [x] Web arayüzünün ekran görüntüleri (`ekran_goruntuleri/`)
- [x] Grafikler ve analizler (`sonuclar/`)

## 4. Sunumlar (→ `sunum/`)
- [ ] Proje sunumu (.pptx) — Gökhan
- [x] Kütüphaneler/kod sunumu (.pptx) — Buğra (`sunum/kod_sunumu.pptx`, betik: `sunum/kod_sunumu_olustur.py`)
- [ ] Son slaytta GitHub linki
- [ ] Yapay zekâ kullanım beyanı slaytı

## 5. Rapor (en fazla 2 sayfa PDF) — Gökhan (→ `rapor/`)
- [ ] Başlık ve kimlik bilgileri (ders, öğrenciler + numaralar, ders sorumlusu, tarihler)
- [ ] 1. Amaç ve problem tanımı
- [ ] 2. Veri seti ve yöntem
- [ ] 3. Uygulama ve bulgular (Tablo 1 + Şekil 1)
- [ ] 4. Sonuç ve değerlendirme (sınırlılıklar: cömert hakem, hakem = özetleyici model, 30 haber, tek referans)
- [ ] 5. Kaynaklar + yapay zekâ kullanım beyanı
- [ ] Biçim kontrolü: A4, 11 punto, 1,15 satır aralığı, kapak yok, en fazla 2 sayfa
- [ ] PDF'e dönüştürme

## 6. Teslim öncesi son kontrol
- [ ] Temiz bir klasörde `git clone` → kurulum → `sunucu.py` çalışıyor mu?
- [ ] README güncel mi?
- [ ] Rapordaki sayılar `sonuclar/tablo.csv` ile aynı mı?
- [ ] Depoda `.env` ya da API anahtarı yok
- [ ] İkimiz de kodu ve sonuçları anlatabiliyor muyuz? (yönerge: "açıklayabilmelidir")
- [ ] Hocaya gönderim: sunum + PDF rapor + GitHub linki (Cuma)
- [ ] Ödev bitince: Gemini API anahtarını AI Studio'dan silme (isteğe bağlı)
