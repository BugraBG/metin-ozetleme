"""
XL-Sum Türkçe veri setini indirir (test ve doğrulama kümeleri) -> veri/ klasörü.

Çalıştırma:
    .venv\\Scripts\\python veri_indir.py

Veri seti: Hasan vd. (2021), XL-Sum. Lisans: CC BY-NC-SA 4.0.
https://huggingface.co/datasets/csebuetnlp/xlsum
"""
import shutil

from huggingface_hub import hf_hub_download

import ayarlar

ayarlar.VERI.mkdir(exist_ok=True)
for kume in ("test", "validation"):
    hedef = ayarlar.VERI / f"xlsum_tr_{kume}.parquet"
    if hedef.exists():
        print(f"{hedef.name} zaten var.")
        continue
    # Hugging Face, veri setinin parquet'e çevrilmiş halini bu dalda tutar.
    yol = hf_hub_download("csebuetnlp/xlsum", f"turkish/{kume}/0000.parquet",
                          repo_type="dataset", revision="refs/convert/parquet")
    shutil.copy(yol, hedef)
    print(f"{hedef.name} indirildi.")
