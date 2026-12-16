"""
Analiz: sonuclar/sonuclar.csv dosyasından özet tabloyu ve grafikleri üretir.
API çağrısı yapmaz; deney bittikten sonra istediğiniz kadar çalıştırabilirsiniz.

Çıktılar (sonuclar/ klasörü):
    tablo.csv / tablo.md     -> teknik başına ortalama skorlar (rapordaki tablo)
    grafik_rouge.png         -> ROUGE karşılaştırması
    grafik_hakem.png         -> LLM-hakem ölçütleri karşılaştırması
    grafik_uzunluk.png       -> özet uzunluklarının dağılımı (referans dahil)
    ornek_ozetler.md         -> sunum için bir haberin 3 teknikle özetleri
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

import ayarlar
from degerlendirme import kelime_sayisi, sonuclari_oku
from ozetleyici import TEKNIKLER

S = ayarlar.SONUC
RENKLER = ["#1C2D5A", "#727D9A", "#B3BAC9"]   # mürekkep mavisinin %100 / %60 / %30 tonları (web/DESIGN.md)
MUREKKEP, KAGIT = "#1C2D5A", "#F4F6F9"
plt.rcParams.update({"text.color": MUREKKEP, "axes.labelcolor": MUREKKEP, "axes.edgecolor": MUREKKEP,
                     "xtick.color": MUREKKEP, "ytick.color": MUREKKEP, "figure.facecolor": "white",
                     "axes.facecolor": "white", "font.size": 10})
ADLAR = {"zero_shot": "Zero-shot", "few_shot": "Few-shot", "yapilandirilmis": "Yapılandırılmış"}

df = sonuclari_oku()
hakemli = "hakem_ort" in df.columns
sira = [t for t in TEKNIKLER if t in df.teknik.unique()]

# ---------------------------------------------------------------- tablo
sutunlar = ["rouge1", "rouge2", "rougeL", "rouge1_kok"]
if hakemli:
    sutunlar += ["sadakat", "kapsam", "akicilik", "kisalik", "hakem_ort"]
sutunlar += ["ozet_kelime", "sikistirma", "sure_sn", "giris_token", "cikti_token"]

tablo = df.groupby("teknik")[sutunlar].mean().reindex(sira).round(3)
tablo.index = [ADLAR[t] for t in tablo.index]
tablo.to_csv(S / "tablo.csv", encoding="utf-8-sig")
try:
    md = tablo.to_markdown()          # 'tabulate' paketi gerekir
except ImportError:
    md = tablo.to_string()
(S / "tablo.md").write_text(md, encoding="utf-8")
print(f"Haber sayısı: {df.id.nunique()} | Referans özet ort. kelime: {df.referans.map(kelime_sayisi).mean():.1f}\n")
print(tablo.T.to_string())


# ---------------------------------------------------------------- grafikler
def gruplu_cubuk(olcutler, etiketler, baslik, dosya, ylim=None):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    genislik = 0.8 / len(sira)
    for i, t in enumerate(sira):
        degerler = df[df.teknik == t][olcutler].mean()
        x = [j + i * genislik for j in range(len(olcutler))]
        cubuklar = ax.bar(x, degerler, genislik, label=ADLAR[t], color=RENKLER[i])
        ax.bar_label(cubuklar, labels=[f"{v:.2f}".replace(".", ",") for v in degerler], fontsize=8, padding=2)
    ax.set_xticks([j + genislik * (len(sira) - 1) / 2 for j in range(len(olcutler))], etiketler)
    ax.set_title(baslik)
    if ylim:
        ax.set_ylim(*ylim)
    ax.legend(frameon=False, ncol=len(sira), loc="upper center", bbox_to_anchor=(0.5, -0.1))
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(S / dosya, dpi=200)
    plt.close(fig)


gruplu_cubuk(["rouge1", "rouge2", "rougeL", "rouge1_kok"],
             ["ROUGE-1", "ROUGE-2", "ROUGE-L", "ROUGE-1 (F5 kök)"],
             "Prompt tekniklerine göre ROUGE F1 (yüksek = referansa daha yakın)", "grafik_rouge.png")

if hakemli:
    gruplu_cubuk(["sadakat", "kapsam", "akicilik", "kisalik", "hakem_ort"],
                 ["Sadakat", "Kapsam", "Akıcılık", "Kısalık", "Ortalama"],
                 "LLM-hakem puanları (1-5)", "grafik_hakem.png", ylim=(0, 5.6))

fig, ax = plt.subplots(figsize=(8, 4.5))
veriler = [df[df.teknik == t].ozet_kelime for t in sira] + [df.drop_duplicates("id").referans.map(kelime_sayisi)]
kutu = ax.boxplot(veriler, tick_labels=[ADLAR[t] for t in sira] + ["Referans (insan)"], patch_artist=True,
                  medianprops={"color": "white", "linewidth": 2})
for yama, renk in zip(kutu["boxes"], RENKLER + ["#FFD84A"]):
    yama.set_facecolor(renk)
for i, medyan in enumerate(kutu["medians"]):          # koyu kutuda beyaz, açık kutularda mürekkep
    medyan.set_color("white" if i == 0 else MUREKKEP)
ax.set_ylabel("Özet uzunluğu (kelime)")
ax.set_title("Özet uzunluklarının dağılımı")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(S / "grafik_uzunluk.png", dpi=200)
plt.close(fig)

# ---------------------------------------------------------------- örnek özetler (sunum için)
ornek_id = df.id.iloc[0]
o = df[df.id == ornek_id]
satirlar = [f"# Örnek: {o.baslik.iloc[0]}\n", f"**Referans (insan):** {o.referans.iloc[0]}\n"]
for _, r in o.iterrows():
    ek = f" | hakem ort: {r.hakem_ort}" if hakemli else ""
    satirlar.append(f"**{ADLAR[r.teknik]}** (ROUGE-1: {r.rouge1}{ek}):\n{r.ozet}\n")
(S / "ornek_ozetler.md").write_text("\n".join(satirlar), encoding="utf-8")

print("\nGrafikler ve tablo sonuclar/ klasörüne yazıldı.")


# ---------------------------------------------------------------- haber bazında karşılaştırma
# Ortalamalar tek başına yanıltabilir. Aynı haber üzerinde teknikleri ikişer ikişer karşılaştırıp
# hangisinin kaç haberde daha yüksek ROUGE-1 aldığını sayarız ("kazanma sayısı").
genis = df.pivot(index="id", columns="teknik", values="rouge1")
ciftler = [("few_shot", "zero_shot"), ("yapilandirilmis", "zero_shot"), ("few_shot", "yapilandirilmis")]
satirlar = ["# Haber bazında karşılaştırma (ROUGE-1)\n",
            f"Toplam {len(genis)} haber. Her satırda: A tekniği kaç haberde B'den yüksek / eşit / düşük ROUGE-1 aldı.\n",
            "| A | B | A daha iyi | Eşit | B daha iyi |", "|---|---|---|---|---|"]
for a, b in ciftler:
    if a in genis and b in genis:
        fark = genis[a] - genis[b]
        satirlar.append(f"| {ADLAR[a]} | {ADLAR[b]} | {(fark > 0).sum()} | {(fark == 0).sum()} | {(fark < 0).sum()} |")
satirlar.append("\n## Teknik başına ROUGE-1 dağılımı\n")
satirlar.append("| Teknik | Ortalama | Std. sapma | En düşük | En yüksek |")
satirlar.append("|---|---|---|---|---|")
for t in sira:
    s = df[df.teknik == t].rouge1
    satirlar.append(f"| {ADLAR[t]} | {s.mean():.3f} | {s.std():.3f} | {s.min():.3f} | {s.max():.3f} |")
(S / "karsilastirma.md").write_text("\n".join(satirlar), encoding="utf-8")
print("\n" + "\n".join(satirlar))

# ---------------------------------------------------------------- en kötü özetler
# Örnek ödevdeki "Model nerede yanılıyor?" bölümünün karşılığı: her teknikte ROUGE-1'i en düşük
# özet ve hakemin tam puan vermediği (sadakat veya kapsam < 5) özetler.
satirlar = ["# En kötü özetler\n"]
for t in sira:
    r = df[df.teknik == t].sort_values("rouge1").iloc[0]
    satirlar += [f"## {ADLAR[t]}: en düşük ROUGE-1 ({r.rouge1:.3f})\n", f"**Haber:** {r.baslik}\n",
                 f"**Referans:** {r.referans}\n", f"**Model özeti ({r.ozet_kelime} kelime):** {r.ozet}\n"]
    if hakemli:
        satirlar.append(f"**Hakem:** sadakat {r.sadakat}, kapsam {r.kapsam}. {r.gerekce}\n")
if hakemli:
    sorunlu = df[(df.sadakat < 5) | (df.kapsam < 4)].sort_values(["sadakat", "kapsam"])
    satirlar.append(f"## Hakemin sadakat < 5 veya kapsam < 4 verdiği özetler ({len(sorunlu)} adet)\n")
    for _, r in sorunlu.iterrows():
        satirlar.append(f"- **{ADLAR[r.teknik]}** · {r.baslik} · sadakat {r.sadakat}, kapsam {r.kapsam}: {r.gerekce}")
(S / "en_kotu_ozetler.md").write_text("\n".join(satirlar), encoding="utf-8")
print(f"\nen_kotu_ozetler.md yazıldı.")
