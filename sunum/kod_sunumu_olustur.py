"""
Kütüphaneler / kod sunumunu (kod_sunumu.pptx) üretir.

Çalıştırma (proje klasöründen):
    python sunum/kod_sunumu_olustur.py

Kod parçaları dosyalardan o an okunur ve her parça için beklenen bir ifade aranır;
kod değişip satır numaraları kayarsa betik hata verir (slaytta yanlış satır numarası kalmasın diye).
Renk ve yazı kuralları web/DESIGN.md ile aynıdır: 3 renk, 60-30-10.
"""
from io import BytesIO
from pathlib import Path

from PIL import Image

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

KOK = Path(__file__).resolve().parent.parent
CIKTI = KOK / "sunum" / "kod_sunumu.pptx"

# --- 3 renk (web/DESIGN.md) ---
KAGIT = RGBColor(0xF4, 0xF6, 0xF9)       # %60
MUREKKEP = RGBColor(0x1C, 0x2D, 0x5A)    # %30
FOSFOR = RGBColor(0xFF, 0xD8, 0x4A)      # %10, yalnızca dolgu
BEYAZ = RGBColor(0xFF, 0xFF, 0xFF)       # kâğıdın açık tonu
SOLUK = RGBColor(0x4A, 0x56, 0x77)       # mürekkebin açık tonu (ikincil yazı)
CIZGI = RGBColor(0xC9, 0xCE, 0xDA)       # mürekkebin çok açık tonu (çizgiler)
TON_FEW, TON_YAP = RGBColor(0x72, 0x7D, 0x9A), RGBColor(0xB3, 0xBA, 0xC9)

BASLIK_YT, METIN_YT, OKUMA_YT, KOD_YT = "Segoe UI", "Segoe UI", "Georgia", "Consolas"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BOS = prs.slide_layouts[6]
SAYAC = [0]


# ------------------------------------------------------------------ yardımcılar

def kod_oku(dosya, bas, son, beklenen):
    """dosya[bas..son] satırlarını döndürür; 'beklenen' ifade bu aralıkta yoksa durur."""
    satirlar = (KOK / dosya).read_text(encoding="utf-8").splitlines()
    parca = satirlar[bas - 1:son]
    metin = "\n".join(parca)
    for b in ([beklenen] if isinstance(beklenen, str) else beklenen):
        if b not in metin:
            raise SystemExit(f"{dosya} {bas}-{son} içinde '{b}' bulunamadı: satır numaralarını güncelleyin.")
    return parca


def satir_bul(dosya, ifade):
    """İfadenin geçtiği ilk satırın numarası (slayttaki 'kodda nerede' tablosunu doğrulamak için)."""
    for i, s in enumerate((KOK / dosya).read_text(encoding="utf-8").splitlines(), 1):
        if ifade in s:
            return i
    raise SystemExit(f"{dosya} içinde '{ifade}' yok.")


def zemin(slayt, renk):
    f = slayt.background.fill
    f.solid()
    f.fore_color.rgb = renk


def kutu(slayt, x, y, w, h, dolgu=None, cizgi=None, kalinlik=0.75, ad=None):
    s = slayt.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    if dolgu is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = dolgu
    if cizgi is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = cizgi
        s.line.width = Pt(kalinlik)
    s.shadow.inherit = False
    if ad:
        s.name = ad
    return s


def _vurgu(run):
    """Fosforlu kalem: yazının arkasına sarı vurgu (a:highlight)."""
    rpr = run._r.get_or_add_rPr()
    hl = etree.SubElement(rpr, qn("a:highlight"))
    clr = etree.SubElement(hl, qn("a:srgbClr"))
    clr.set("val", "FFD84A")
    # şema sırası: solidFill, highlight, latin...
    latin = rpr.find(qn("a:latin"))
    if latin is not None:
        latin.addprevious(hl)


def yazi(slayt, x, y, w, h, parcalar, boyut=15, renk=MUREKKEP, yt=METIN_YT, kalin=False,
         hiza=PP_ALIGN.LEFT, dikey=MSO_ANCHOR.TOP, satir_arasi=None, paragraf_sonra=0, ad=None):
    """
    parcalar: str | list[paragraf]; paragraf: str | list[(metin, {seçenekler})]
    seçenekler: kalin, vurgu, renk, yt, boyut, italik
    """
    tb = slayt.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if ad:
        tb.name = ad
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = dikey
    if isinstance(parcalar, str):
        parcalar = [parcalar]
    for i, para in enumerate(parcalar):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = hiza
        if satir_arasi:
            p.line_spacing = satir_arasi
        p.space_after = Pt(paragraf_sonra)
        if isinstance(para, str):
            para = [(para, {})]
        for metin, sec in para:
            r = p.add_run()
            r.text = metin
            f = r.font
            f.size = Pt(sec.get("boyut", boyut))
            f.bold = sec.get("kalin", kalin)
            f.italic = sec.get("italik", False)
            f.name = sec.get("yt", yt)
            f.color.rgb = sec.get("renk", renk)
            if sec.get("vurgu"):
                _vurgu(r)
    return tb


def yeni_slayt(baslik, notlar, vurgu_kelime=None, koyu=False):
    """İçerik slaytı: başlık hep aynı yerde; alt bilgi ve sayfa numarası hep aynı yerde."""
    s = prs.slides.add_slide(BOS)
    SAYAC[0] += 1
    zemin(s, MUREKKEP if koyu else KAGIT)
    renk = KAGIT if koyu else MUREKKEP
    if vurgu_kelime and vurgu_kelime in baslik:
        once, sonra = baslik.split(vurgu_kelime, 1)
        para = [(once, {}), (vurgu_kelime, {"vurgu": True, "renk": MUREKKEP}), (sonra, {})]
    else:
        para = [(baslik, {})]
    yazi(s, 0.6, 0.45, 12.1, 0.8, [para], boyut=30, kalin=True, yt=BASLIK_YT, renk=renk, ad="Başlık")
    yazi(s, 0.6, 7.0, 8, 0.3, "Grup 7 VakitsizAI  |  Üretken Yapay Zekâ ile Metin Özetleme", boyut=10,
         renk=CIZGI if koyu else SOLUK, ad="Alt bilgi")
    yazi(s, 11.7, 7.0, 1.03, 0.3, str(SAYAC[0]), boyut=10, renk=CIZGI if koyu else SOLUK,
         hiza=PP_ALIGN.RIGHT, ad="Sayfa numarası")
    s.notes_slide.notes_text_frame.text = notlar
    return s


def kod_karti(slayt, x, y, w, dosya, bas, son, beklenen, vurgulu=(), boyut=11.5):
    """
    Satır numaralı gerçek kod. vurgulu: fosforlu kalemle işaretlenecek satır numaraları.
    Ortak girinti silinir; karta sığmayan satır numarasız devam satırına kırılır (kod kesilmez).
    """
    satirlar = [t.rstrip() for t in kod_oku(dosya, bas, son, beklenen)]
    girinti = min((len(t) - len(t.lstrip()) for t in satirlar if t.strip()), default=0)
    satirlar = [t[girinti:] for t in satirlar]
    ic = 0.18
    karakter = boyut * 0.55 / 72               # Consolas: bir karakter = 0,55 em
    sigan = int((w - 0.24 - 0.05) / karakter) - 5   # 5 karakter satır numarası için
    gorunen = []                               # (satır_no | None, metin, kaynak_satır_no)
    for i, t in enumerate(satirlar):
        no = bas + i
        ilk = True
        while True:
            kes = sigan
            if len(t) > sigan:                 # kelime ortasından değil, boşluktan kır
                bosluk = t.rfind(" ", 0, sigan)
                if bosluk > sigan // 2:
                    kes = bosluk + 1
            parca, t = t[:kes], t[kes:]
            gorunen.append((no if ilk else None, parca, no))
            if not t:
                break
            t = "    " + t.lstrip() if t.strip() else ""
            if not t:
                break
            ilk = False
    adim = boyut * 1.32 / 72                   # bir satırın yüksekliği (inç)
    h = ic * 2 + adim * len(gorunen)
    yazi(slayt, x, y - 0.34, w, 0.28, [[("Gerçek kod  ", {"kalin": True}), (f"{dosya}, satır {bas}–{son}", {})]],
         boyut=11, renk=SOLUK, ad="Kod başlığı")
    kutu(slayt, x, y, w, h, dolgu=BEYAZ, cizgi=CIZGI, ad="Kod kartı")
    for i, (_, _, kaynak) in enumerate(gorunen):
        if kaynak in vurgulu:
            kutu(slayt, x + 0.06, y + ic + adim * i - 0.01, w - 0.12, adim + 0.02, dolgu=FOSFOR, ad=f"Vurgu satır {kaynak}")
    paras = [[(f"{no:>3}  " if no else "     ", {"renk": TON_FEW}), (t or " ", {})] for no, t, _ in gorunen]
    tb = yazi(slayt, x + 0.12, y + ic, w - 0.24, h - 2 * ic, paras, boyut=boyut, yt=KOD_YT, ad="Kod")
    for p in tb.text_frame.paragraphs:
        p.line_spacing = Pt(boyut * 1.32)
    tb.text_frame.word_wrap = False
    return y + h


def nerede_tablosu(slayt, x, y, w, satirlar, baslik="Kodda nerede?"):
    """(dosya_ve_satir, açıklama) satırları: tablo değil, hizalı iki sütun + ince ayraçlar."""
    yazi(slayt, x, y, w, 0.35, baslik, boyut=16, kalin=True, yt=BASLIK_YT)
    y += 0.5
    for ref, aciklama in satirlar:
        kutu(slayt, x, y - 0.08, w, 0.01, dolgu=CIZGI)
        yazi(slayt, x, y, 2.3, 0.6, [[(ref, {"kalin": True})]], boyut=12, yt=KOD_YT)
        yazi(slayt, x + 2.4, y, w - 2.4, 0.6, aciklama, boyut=13)
        y += 0.66
    return y


def kutuphane_slayti(ad, surum, nedir, nerede, kod, notlar, alt_not=None):
    s = yeni_slayt(f"{ad}", notlar, vurgu_kelime=ad)
    yazi(s, 0.6, 1.25, 6.0, 0.3, f"{ad}=={surum}", boyut=13, renk=SOLUK, yt=KOD_YT)
    yazi(s, 0.6, 1.75, 5.7, 1.4, [[("Nedir?  ", {"kalin": True, "yt": BASLIK_YT}), (nedir, {})]],
         boyut=15, yt=OKUMA_YT, satir_arasi=1.15)
    nerede_tablosu(s, 0.6, 3.2, 5.7, nerede)
    alt = kod_karti(s, 6.75, 1.75, 6.0, *kod)
    if alt_not:
        yazi(s, 6.75, alt + 0.3, 6.0, 0.8, alt_not, boyut=13, renk=SOLUK, yt=OKUMA_YT, satir_arasi=1.1)
    return s


def ok(slayt, x, y, w=0.35):
    o = slayt.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(0.22))
    o.fill.solid()
    o.fill.fore_color.rgb = MUREKKEP
    o.line.fill.background()
    o.shadow.inherit = False
    return o


# ------------------------------------------------------------------ 1. kapak

s = prs.slides.add_slide(BOS)
SAYAC[0] += 1
zemin(s, MUREKKEP)
yazi(s, 0.9, 1.6, 11.5, 0.5, "EBLG463 Yapay Zekâ ve Makine Öğrenimi  |  Bonus Final Projesi", boyut=14, renk=CIZGI)
yazi(s, 0.9, 2.2, 11.5, 1.2, [[("Kod", {"vurgu": True, "renk": MUREKKEP}), (" ve kütüphaneler", {})]],
     boyut=54, kalin=True, yt=BASLIK_YT, renk=KAGIT)
yazi(s, 0.9, 3.35, 11.5, 0.6, "Üretken Yapay Zekâ ile Metin Özetleme: projenin her dosyası ve her kütüphanesi",
     boyut=22, renk=KAGIT, yt=OKUMA_YT)
yazi(s, 0.9, 5.2, 11.5, 1.2, ["Buğra Gökburun  ·  Gökhan Çınar   (Grup 7 VakitsizAI)",
                              "Dr. Savaş Ünsal  |  github.com/BugraBG/metin-ozetleme"],
     boyut=15, renk=CIZGI, paragraf_sonra=6)
s.notes_slide.notes_text_frame.text = (
    "Bu sunumda projenin kodunu anlatıyoruz: hangi kütüphaneyi neden kullandık ve her dosya ne yapıyor. "
    "Projenin kendisi (problem, yöntem, sonuçlar) ayrı proje sunumunda. Tüm kod GitHub'da.")

# ------------------------------------------------------------------ 2. proje yapısı

s = yeni_slayt("Proje yapısı: veri nereden girer, sonuç nereden çıkar",
               "Akışı soldan sağa anlatın. veri_indir.py haberleri indirir. ozetleyici.py Gemini'ye üç farklı "
               "talimatla özet yazdırır. degerlendirme.py her özete ROUGE ve hakem puanı verir. deney.py bunu 30 haber "
               "için tekrarlar ve CSV'ye yazar. analiz.py CSV'den tablo ve grafik çıkarır. sunucu.py ile web arayüzü "
               "aynı fonksiyonları tek bir haber için canlı çalıştırır. ayarlar.py hepsinin ortak ayar dosyası; API "
               "anahtarı kodda değil .env dosyasında durur.", vurgu_kelime="veri nereden girer")
adimlar = [("veri_indir.py", "XL-Sum Türkçe\nhaberleri indirir"),
           ("ozetleyici.py", "Gemini'ye 3 farklı\ntalimatla özetletir"),
           ("degerlendirme.py", "ROUGE + LLM-hakem\npuanı verir"),
           ("deney.py", "30 haber × 3 teknik\n→ sonuclar.csv"),
           ("analiz.py", "Tablo, grafik,\nkarşılaştırma")]
x = 0.6
for i, (ad, ne) in enumerate(adimlar):
    kutu(s, x, 1.7, 2.05, 1.55, dolgu=BEYAZ, cizgi=MUREKKEP, kalinlik=1.25, ad=f"Adım {ad}")
    yazi(s, x + 0.15, 1.85, 1.8, 0.35, [[(ad, {"kalin": True})]], boyut=13, yt=KOD_YT)
    yazi(s, x + 0.15, 2.3, 1.8, 0.9, ne, boyut=13)
    if i < len(adimlar) - 1:
        ok(s, x + 2.12, 2.37, 0.38)
    x += 2.57
# alt sıra: canlı arayüz
kutu(s, 0.6, 3.75, 12.13, 1.2, dolgu=BEYAZ, cizgi=CIZGI, ad="Arayüz")
yazi(s, 0.85, 3.92, 3.0, 0.35, [[("sunucu.py", {"kalin": True})]], boyut=13, yt=KOD_YT)
yazi(s, 0.85, 4.3, 5.4, 0.6, "Web arayüzünün arka ucu. Aynı özetleme ve puanlama fonksiyonlarını tek bir haber için canlı çalıştırır.",
     boyut=13)
yazi(s, 6.6, 3.92, 3.0, 0.35, [[("web/index.html", {"kalin": True})]], boyut=13, yt=KOD_YT)
yazi(s, 6.6, 4.3, 5.9, 0.6, "Tarayıcıda açılan arayüz: haber yapıştır, 3 tekniği yan yana gör, ortak kelimeler işaretli.",
     boyut=13)
# en alt: ayarlar
yazi(s, 0.6, 5.35, 12.1, 1.1,
     [[("ayarlar.py", {"kalin": True, "yt": KOD_YT}),
       ("  Tüm dosyaların ortak ayarları: klasör yolları, model adı, istekler arası bekleme, rastgelelik tohumu (42). "
        "API anahtarı kodda yazmaz, ", {}), (".env", {"yt": KOD_YT}), (" dosyasından okunur ve GitHub'a gönderilmez.", {})]],
     boyut=14, yt=OKUMA_YT, satir_arasi=1.15)

# ------------------------------------------------------------------ 3. kütüphaneler tablosu

s = yeni_slayt("Kullandığımız 8 kütüphane",
               "requirements.txt dosyasında sürümler sabit (== ile), böylece herkesin bilgisayarında aynı kurulum olur. "
               "Model eğitmediğimiz için PyTorch veya scikit-learn gibi eğitim kütüphanelerine ihtiyaç yok: modelin "
               "kendisi Google'ın sunucusunda çalışıyor, biz ona internet üzerinden istek atıyoruz (google-genai). "
               "Web sunucusu için ek kütüphane kullanmadık, Python'un kendi http.server modülü yetti.",
               vurgu_kelime="8 kütüphane")
kutuphaneler = [
    ("google-genai", "3.11.0", "Gemini modeline istek atma", "ozetleyici.py"),
    ("pydantic", "2.14.4", "Hakemin JSON cevabının yapısı", "degerlendirme.py"),
    ("rouge-score", "0.1.2", "ROUGE-1 / 2 / L hesaplama", "degerlendirme.py"),
    ("pandas", "3.1.2", "Veri okuma, tablo, ortalamalar", "deney.py · analiz.py"),
    ("pyarrow", "26.0.1", "Parquet veri dosyalarını okuma", "pandas üzerinden"),
    ("matplotlib", "3.11.2", "Grafikler (PNG)", "analiz.py"),
    ("python-dotenv", "1.2.4", "API anahtarını .env'den okuma", "ayarlar.py"),
    ("huggingface_hub", "2.7.0", "Veri setini indirme", "veri_indir.py"),
]
tablo = s.shapes.add_table(len(kutuphaneler) + 1, 4, Inches(0.6), Inches(1.5), Inches(12.13), Inches(4.6)).table
for j, (bas, gen) in enumerate(zip(["Kütüphane", "Sürüm", "Ne için", "Nerede"], [2.6, 1.4, 5.0, 3.13])):
    tablo.columns[j].width = Inches(gen)
for i, satir in enumerate([("Kütüphane", "Sürüm", "Ne için", "Nerede")] + kutuphaneler):
    for j, deger in enumerate(satir):
        h = tablo.cell(i, j)
        h.fill.solid()
        h.fill.fore_color.rgb = MUREKKEP if i == 0 else (BEYAZ if i % 2 else KAGIT)
        h.margin_left = h.margin_right = Inches(0.14)
        h.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = h.text_frame.paragraphs[0]
        p.text = ""
        r = p.add_run()
        r.text = deger
        r.font.size = Pt(14 if i else 13)
        r.font.bold = i == 0 or j == 0
        r.font.name = KOD_YT if (i and j in (0, 1)) else METIN_YT
        r.font.color.rgb = KAGIT if i == 0 else MUREKKEP
yazi(s, 0.6, 6.3, 12.1, 0.5,
     [[("Python standart kütüphanesi: ", {"kalin": True}),
       ("http.server ve json (web sunucusu), re (kelime ayırma), argparse (komut satırı), time (bekleme)", {})]],
     boyut=13, renk=SOLUK)

# ------------------------------------------------------------------ 4. google-genai

kutuphane_slayti(
    "google-genai", "3.11.0",
    "Google'ın Gemini modelleri için resmî Python kütüphanesi. Modele metin gönderir, cevabı alır. "
    "Projenin \"üretken yapay zekâ\" kısmı bu kütüphane üzerinden çalışır.",
    [(f"ozetleyici.py {satir_bul('ozetleyici.py', 'genai.Client(')}", "API anahtarıyla bağlantı (istemci) kurulur"),
     ("ozetleyici.py 45–50", "Ayarlar: sistem talimatı, sıcaklık (temperature), JSON şeması"),
     (f"ozetleyici.py {satir_bul('ozetleyici.py', 'generate_content(')}", "Modele istek atılır, özet döner"),
     ("ozetleyici.py 56–62", "429 / 5xx hatasında bekleyip yeniden dener")],
    ("ozetleyici.py", 45, 55, ["GenerateContentConfig", "generate_content", "return cevap"], (54,)),
    "Gemini'ye bağlanan tek yer burası. temperature (sıcaklık) modelin ne kadar 'yaratıcı' olacağını belirler: "
    "özet için 0,2 (tutarlı), hakem için 0 (her seferinde aynı puan). Sarı satır asıl isteğin atıldığı satır. "
    "Ücretsiz kotada sık sık 429 (çok fazla istek) ve 503 (sunucu yoğun) hatası aldık; kod bu durumda 20, 40, 80 "
    "saniye bekleyip yeniden deniyor, deney bu sayede yarıda kalmadı.",
    alt_not="Model: gemini-2.5-flash. Daha yeni bir model de denendi: kalite benzer, ama cevap 2 sn yerine 13 sn sürdü.")

# ------------------------------------------------------------------ 5. rouge-score

s = kutuphane_slayti(
    "rouge-score", "0.1.2",
    "Özet değerlendirmede standart ölçüt olan ROUGE'u hesaplar: model özeti ile insan yazımı özet arasındaki "
    "ortak kelime oranı (0–1 arası F1).",
    [("degerlendirme.py 43–57", "Kendi Türkçe kelime ayırıcımız"),
     ("degerlendirme.py 60–61", "ROUGE-1/2/L ve F5 kök puanlayıcıları"),
     ("degerlendirme.py 64–74", "rouge_hesapla(): F1 değerlerini döndürür")],
    ("degerlendirme.py", 53, 61, ["def tokenize", "RougeScorer", "kok_uzunlugu=5"], (54, 61)),
    "Hazır kütüphane kelimeleri yalnızca a-z harfleriyle ayırıyordu: 'göçmen' kelimesi 'g', 'men' diye "
    "parçalanıyordu. Bu yüzden Türkçe harfleri tanıyan kendi ayırıcımızı yazdık (54. satır). İkinci sorun ekler: "
    "'seçimde' ile 'seçimler' farklı kelime sayılıyor. Çözüm F5 kök: her kelimenin ilk 5 harfi alınır (61. satır). "
    "Örnek: aynı anlamdaki iki cümlede düz ROUGE-1 0,44, kökle 0,89.",
    alt_not="Örnek: \"İstanbul seçimlerinde oylar sayıldı\" ↔ \"İstanbul'daki seçimde oylar sayılıyor\" "
            "→ ROUGE-1 0,44; F5 kökle 0,89.")

# ------------------------------------------------------------------ 6. pydantic + hakem

kutuphane_slayti(
    "pydantic", "2.14.4",
    "Veri yapısı tanımlama kütüphanesi. LLM-hakemin cevabını serbest metin yerine, alanları belli bir JSON "
    "olarak almak için kullandık; böylece puanları kod doğrudan okuyabiliyor.",
    [("degerlendirme.py 87–93", "HakemPuani: 4 puan + gerekçe alanları"),
     (f"degerlendirme.py {satir_bul('degerlendirme.py', 'json_semasi=HakemPuani')}", "Şema Gemini'ye verilir, sıcaklık 0"),
     ("ozetleyici.py 48–49", "JSON cevap modu (response_schema)")],
    ("degerlendirme.py", 87, 93, ["class HakemPuani", "sadakat", "gerekce"], (89,)),
    "LLM-hakem: ayrı bir Gemini çağrısı, özeti haber metniyle karşılaştırıp dört ölçütte 1-5 puan veriyor. "
    "Her alanın açıklaması (description) modele talimat olarak gidiyor. Sadakat en önemlisi: özette metinde "
    "olmayan bilgi var mı? Hakem deneyde gerçek bir hata yakaladı: bir özet 'Leicester City' yerine 'Stoke City' "
    "yazmıştı. Sınırlılık: hakem cömert, puanlar 5'e yığılıyor.",
    alt_not="Hakem deneyde bir uydurmayı yakaladı: \"Leicester City\" yerine \"Stoke City\" yazan özete sadakat 4.")

# ------------------------------------------------------------------ 7. pandas + pyarrow

kutuphane_slayti(
    "pandas", "3.1.2",
    "Tablo biçimindeki veriyle çalışma kütüphanesi. Veri setini okuma, haber seçme, sonuçları CSV'ye yazma ve "
    "teknik başına ortalama alma işlerini yapar. Parquet dosyalarını pyarrow yardımıyla okur.",
    [("deney.py 29–32", "300–900 kelimelik haberlerden 30'unu seçer"),
     (f"deney.py {satir_bul('deney.py', '.to_csv(')}", "Her özetten sonra CSV'ye kaydeder"),
     (f"analiz.py {satir_bul('analiz.py', 'groupby(')}", "Teknik başına ortalamalar (tablo)"),
     (f"analiz.py {satir_bul('analiz.py', '.pivot(')}", "Haber bazında karşılaştırma")],
    ("deney.py", 23, 32, ["read_parquet", "between(300, 900)", "random_state"], (31, 32)),
    "random_state=42 sabit tohum: kod her çalıştığında aynı 30 haber seçilir, sonuçlar tekrarlanabilir. "
    "between(300, 900): ödev 'uzun metin' istediği için kısa haberleri eledik. Few-shot örnekleri ise ayrı "
    "doğrulama kümesinden seçiliyor (ozetleyici.py 83-85), test haberleri örnek olarak gösterilmiyor.",
    alt_not="Few-shot örnekleri test kümesinden değil doğrulama kümesinden seçilir (ozetleyici.py 83–85): veri sızıntısı yok.")

# ------------------------------------------------------------------ 8. matplotlib

s = yeni_slayt("matplotlib", "analiz.py üç grafik çiziyor ve PNG olarak kaydediyor. Agg arka ucu ekran açmadan "
               "dosyaya çizmeyi sağlar. Renkler web arayüzüyle aynı: mürekkep mavisinin üç tonu, her teknik bir ton. "
               "Kutu grafiği uzunluk dağılımını gösteriyor: zero-shot özetleri insan özetinden yaklaşık 5,5 kat uzun.",
               vurgu_kelime="matplotlib")
yazi(s, 0.6, 1.25, 6.0, 0.3, "matplotlib==3.11.2", boyut=13, renk=SOLUK, yt=KOD_YT)
yazi(s, 0.6, 1.75, 5.7, 1.2, [[("Nedir?  ", {"kalin": True, "yt": BASLIK_YT}),
                               ("Python'un grafik kütüphanesi. Sonuç tablosundan çubuk ve kutu grafikleri çizip PNG olarak kaydeder.", {})]],
     boyut=15, yt=OKUMA_YT, satir_arasi=1.15)
nerede_tablosu(s, 0.6, 3.05, 5.7, [
    ("analiz.py 12–15", "Ekransız çizim modu (Agg)"),
    ("analiz.py 23–27", "Arayüzle aynı 3 renk"),
    (f"analiz.py {satir_bul('analiz.py', 'def gruplu_cubuk')}", "ROUGE ve hakem çubuk grafikleri"),
    (f"analiz.py {satir_bul('analiz.py', 'ax.boxplot')}", "Özet uzunluğu kutu grafiği")])
s.shapes.add_picture(str(KOK / "sonuclar" / "grafik_uzunluk.png"), Inches(6.75), Inches(1.75), width=Inches(6.0))
yazi(s, 6.75, 5.25, 6.0, 0.6, "Çıktı: sonuclar/grafik_uzunluk.png. Zero-shot özetleri ortalama 126,5 kelime, insan özeti 23,2.",
     boyut=12, renk=SOLUK, yt=OKUMA_YT)

# ------------------------------------------------------------------ 9. dotenv + huggingface_hub

s = yeni_slayt("python-dotenv ve huggingface_hub",
               "İki küçük ama önemli kütüphane. python-dotenv: API anahtarı bir şifre gibidir; koda yazsaydık GitHub'a "
               "gidecek ve herkes görebilecekti. Bu yüzden .env dosyasında tutuluyor, .gitignore ile depoya gönderilmiyor; "
               "depoda yalnızca boş bir örnek (.env.example) var. huggingface_hub: veri setini depoya koymak yerine "
               "indirme betiği yazdık; böylece depo küçük kalıyor ve verinin lisansına (CC BY-NC-SA) uyuluyor.",
               vurgu_kelime="python-dotenv")
yazi(s, 0.6, 1.25, 6.0, 0.3, "python-dotenv==1.2.4", boyut=13, renk=SOLUK, yt=KOD_YT)
yazi(s, 0.6, 1.75, 5.7, 1.3, [[("Nedir?  ", {"kalin": True, "yt": BASLIK_YT}),
                               ("API anahtarını koddan ayrı, .env dosyasından okur. Anahtar GitHub'a hiç gitmez.", {})]],
     boyut=15, yt=OKUMA_YT, satir_arasi=1.15)
alt1 = kod_karti(s, 0.6, 3.05, 5.9, "ayarlar.py", 17, 26, ["load_dotenv", "GEMINI_API_KEY", "OZET_MODELI", "ISTEK_ARASI_BEKLEME"], (17, 19), boyut=11)
yazi(s, 6.75, 1.25, 6.0, 0.3, "huggingface_hub==2.7.0", boyut=13, renk=SOLUK, yt=KOD_YT)
yazi(s, 6.75, 1.75, 6.0, 1.3, [[("Nedir?  ", {"kalin": True, "yt": BASLIK_YT}),
                                ("Hugging Face'teki XL-Sum veri setinin Türkçe test ve doğrulama dosyalarını indirir.", {})]],
     boyut=15, yt=OKUMA_YT, satir_arasi=1.15)
kod_karti(s, 6.75, 3.05, 6.0, "veri_indir.py", 23, 24, ["hf_hub_download"], (23,), boyut=11)
yazi(s, 6.75, 4.65, 6.0, 2.0,
     ["Neden veriyi depoya koymadık?  Depo küçük kalsın ve veri setinin lisansına (CC BY-NC-SA 4.0) uyulsun diye. "
      "Kurulumda tek komutla iner:  python veri_indir.py"],
     boyut=14, yt=OKUMA_YT, satir_arasi=1.15, renk=SOLUK)
yazi(s, 0.6, alt1 + 0.3, 5.9, 0.8, "Model adı ve bekleme süresi de .env'den değiştirilebilir; kod değişmez.",
     boyut=13, yt=OKUMA_YT, renk=SOLUK)

# ------------------------------------------------------------------ 10. ozetleyici.py

s = yeni_slayt("ozetleyici.py: üç teknik, tek fonksiyon",
               "Projenin kalbi. prompt_olustur() fonksiyonu tekniğe göre modele gidecek metni hazırlıyor. Zero-shot: "
               "yalnızca 'özetle'. Few-shot: önce iki örnek haber ve insan özeti, sonra bizim haber. Yapılandırılmış: "
               "sistem talimatında rol ('haber editörü'), mesajda dört kural. Model hiç değişmiyor, sadece bu metin "
               "değişiyor: prompt engineering budur. temizle(): few-shot cevabı bazen örnekleri taklit edip 'Özet:' "
               "diye başlıyordu, bu etiketi siliyoruz.", vurgu_kelime="ozetleyici.py")
nerede_tablosu(s, 0.6, 1.3, 5.1, [
    (f"satır {satir_bul('ozetleyici.py', 'TEKNIKLER = {')}", "Üç tekniğin adları"),
    ("satır 76–85", "Few-shot örnekleri (doğrulama kümesi)"),
    ("satır 91–123", "prompt_olustur(): tekniğe göre metin"),
    ("satır 126–135", "temizle(): baştaki \"Özet:\" silinir"),
    (f"satır {satir_bul('ozetleyici.py', 'def ozetle(')}–155", "ozetle(): özet + süre + token sayısı")],
    baslik="Dosyada neler var?")
alt = kod_karti(s, 6.0, 1.65, 6.73, "ozetleyici.py", 95, 105, ["zero_shot", "few_shot", "Örnek {i}"], (96, 101), boyut=10)
kod_karti(s, 6.0, alt + 0.55, 6.73, "ozetleyici.py", 113, 118, ["Kurallar", "35 kelime"], (114,), boyut=10)

# ------------------------------------------------------------------ 11. deney.py

s = yeni_slayt("deney.py: 30 haber × 3 teknik = 90 özet",
               "Deney döngüsü: her haber için her teknikle özet al, ROUGE hesapla, hakeme puanlat, satırı kaydet. "
               "Önemli tasarım: her özetten sonra CSV'ye yazılıyor ve tekrar çalıştırılınca biten satırlar atlanıyor. "
               "Ücretsiz kotada deney yaklaşık 1,5 saat sürdü, arada sunucu hataları oldu; bu sayede hiç veri kaybetmedik. "
               "İstekler arasında 6 saniye bekleniyor (dakikadaki istek sınırına takılmamak için).",
               vurgu_kelime="deney.py")
nerede_tablosu(s, 0.6, 1.3, 5.1, [
    ("satır 23–32", "haber_sec(): 30 haber, tohum 42"),
    ("satır 35–42", "Önceki sonuçları oku / kaydet"),
    ("satır 53, 63–64", "Biten (haber, teknik) çiftlerini atla"),
    ("satır 67–82", "Özet + ROUGE + sıkıştırma oranı"),
    ("satır 84–86", "LLM-hakem puanı"),
    ("satır 89", "Her adımda CSV'ye kaydet")],
    baslik="Dosyada neler var?")
alt = kod_karti(s, 6.0, 1.65, 6.73, "deney.py", 60, 68, ["for _, haber", "in yapilanlar", "ozetle("], (63, 67), boyut=11)
kod_karti(s, 6.0, alt + 0.55, 6.73, "deney.py", 84, 89, ["hakem_puanla", "kaydet(satirlar)"], (89,), boyut=11)

# ------------------------------------------------------------------ 12. analiz.py

s = yeni_slayt("analiz.py: ortalamalar yetmez, haber haber karşılaştırma",
               "analiz.py API çağrısı yapmıyor, yalnızca CSV'yi okuyor. Ortalamaların yanında haber bazında "
               "karşılaştırma da yapıyoruz: aynı haberde hangi teknik daha yüksek ROUGE aldı? Few-shot 30 haberin "
               "26'sında zero-shot'tan iyi. Bu, farkın birkaç uç örnekten değil, neredeyse her haberden geldiğini "
               "gösteriyor. Ayrıca en kötü özetleri bir dosyaya yazıyoruz (en_kotu_ozetler.md): model nerede yanılıyor?",
               vurgu_kelime="haber haber")
kod_karti(s, 0.6, 1.65, 6.2, "analiz.py", 116, 119, ["for a, b", "fark = ", "fark > 0"], (118,), boyut=10.5)
yazi(s, 0.6, 3.55, 6.2, 0.35, "Sonuç (sonuclar/karsilastirma.md)", boyut=16, kalin=True, yt=BASLIK_YT)
kars = [("Few-shot  >  Zero-shot", "26 / 30"), ("Yapılandırılmış  >  Zero-shot", "26 / 30"),
        ("Few-shot  >  Yapılandırılmış", "18 / 30")]
y = 4.05
for ad, deger in kars:
    kutu(s, 0.6, y - 0.08, 6.2, 0.01, dolgu=CIZGI)
    yazi(s, 0.6, y, 4.2, 0.5, ad, boyut=15)
    yazi(s, 4.9, y - 0.1, 1.9, 0.6, [[(deger, {"kalin": True, "vurgu": deger.startswith("26")})]], boyut=22,
         yt=BASLIK_YT, hiza=PP_ALIGN.RIGHT)
    y += 0.7
s.shapes.add_picture(str(KOK / "sonuclar" / "grafik_rouge.png"), Inches(7.1), Inches(1.65), width=Inches(5.65))
yazi(s, 7.1, 4.95, 5.65, 1.2, "Çıktılar: tablo.csv, 3 grafik, karsilastirma.md, en_kotu_ozetler.md. "
     "API çağrısı yapmaz; deney bittikten sonra istenildiği kadar çalıştırılabilir.", boyut=12, renk=SOLUK, yt=OKUMA_YT)

# ------------------------------------------------------------------ 13. sunucu.py + web

s = yeni_slayt("sunucu.py ve web arayüzü",
               "Web arayüzü için Flask gibi ek bir kütüphane kullanmadık; Python'un kendi http.server modülü yetti. "
               "Tarayıcı dört adrese istek atıyor (tabloda). Güvenlik: sunucu yalnızca bu bilgisayardan (127.0.0.1) "
               "erişilebilir ve web klasörü dışındaki dosyaları vermez (157-159. satırlar). Arayüzde sarı işaretli "
               "kelimeler özette ve insan özetinde ortak olan kelimeler: ROUGE'un ölçtüğü şeyin gözle görülen hali.",
               vurgu_kelime="sunucu.py")
nerede_tablosu(s, 0.6, 1.3, 5.9, [
    ("GET /api/ornek", "Veri setinden rastgele bir haber"),
    ("POST /api/ozetle", "Özet + ROUGE + hakem puanı"),
    ("GET /api/deney", "Deney tablosu ve bulgular"),
    ("GET /api/yontem", "Modele giden gerçek promptlar")],
    baslik="Arayüzün istek attığı adresler")
kod_karti(s, 0.6, 4.55, 5.9, "sunucu.py", 162, 167, ["do_POST", "json.loads", "ozetle_ve_degerlendir"], (166,), boyut=10.5)
_kirp = Image.open(KOK / "sunum_malzemesi" / "ekran_goruntuleri" / "2_ozetler_zero_few.jpg").crop((310, 62, 1245, 500))
_akis = BytesIO()
_kirp.save(_akis, "PNG")
_akis.seek(0)
_res = s.shapes.add_picture(_akis, Inches(6.85), Inches(1.3), width=Inches(5.9))
_res.line.color.rgb = CIZGI
_res.line.width = Pt(0.75)
_alt = 1.3 + 5.9 * _kirp.height / _kirp.width
yazi(s, 6.85, _alt + 0.25, 5.9, 1.2, "Arayüzde zero-shot özeti: 105 kelime, sistem \"özet değil, rapor gibi\" uyarısı veriyor. "
     "Sarı işaretli kelimeler insan yazımı özette de geçiyor: ROUGE'un saydığı ortak kelimeler.",
     boyut=13, renk=SOLUK, yt=OKUMA_YT, satir_arasi=1.1)

# ------------------------------------------------------------------ 14. çalıştırma + beyan (koyu)

s = yeni_slayt("Nasıl çalıştırılır", "Kurulum dört komut, çalıştırma üç komut. Hazır sonuçlar depoda olduğu için "
               "analiz ve arayüz, deney yeniden çalıştırılmadan denenebilir. Son paragraf yapay zekâ kullanım beyanı: "
               "yönerge kullanılan yapay zekâ araçlarının belirtilmesini istiyor.", vurgu_kelime="çalıştırılır", koyu=True)
komutlar = [("Kurulum", ["python -m venv .venv", r".venv\Scripts\pip install -r requirements.txt",
                         r".venv\Scripts\python veri_indir.py", "copy .env.example .env   (anahtarı yaz)"]),
            ("Çalıştırma", [r".venv\Scripts\python deney.py --n 30", r".venv\Scripts\python analiz.py",
                            r".venv\Scripts\python sunucu.py   → 127.0.0.1:8000"])]
x = 0.6
for baslik, satirlar in komutlar:
    yazi(s, x, 1.45, 5.9, 0.35, baslik, boyut=16, kalin=True, yt=BASLIK_YT, renk=KAGIT)
    yazi(s, x, 1.95, 5.95, 2.2, satirlar, boyut=13, yt=KOD_YT, renk=KAGIT, paragraf_sonra=8)
    x += 6.25
kutu(s, 0.6, 4.2, 5.5, 0.6, dolgu=FOSFOR, ad="GitHub")
yazi(s, 0.8, 4.2, 5.2, 0.6, [[("github.com/BugraBG/metin-ozetleme", {"kalin": True})]],
     boyut=18, yt=KOD_YT, renk=MUREKKEP, dikey=MSO_ANCHOR.MIDDLE)
yazi(s, 0.6, 5.1, 12.1, 1.6,
     [[("Yapay zekâ kullanımı:  ", {"kalin": True, "yt": BASLIK_YT}),
       ("Özetleme ve değerlendirmede Google Gemini 2.5 Flash modeli kullanılmıştır. Kodun yazılması, web arayüzünün "
        "tasarımı ve geliştirilmesi, sonuçların analizi ve bu sunumun hazırlanmasında Claude (Anthropic) yapay zekâ "
        "asistanından destek alınmıştır.", {})]],
     boyut=14, yt=OKUMA_YT, renk=KAGIT, satir_arasi=1.15)

prs.save(CIKTI)
print(f"{SAYAC[0]} slayt -> {CIKTI}")
