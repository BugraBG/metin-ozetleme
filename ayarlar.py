"""
Projenin ortak ayarları.

API anahtarı koda yazılmaz; .env dosyasından okunur. Böylece kod
paylaşıldığında anahtar sızmaz.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

KOK = Path(__file__).parent          # proje klasörü
VERI = KOK / "veri"
SONUC = KOK / "sonuclar"
SONUC.mkdir(exist_ok=True)

load_dotenv(KOK / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
# Özet üreten model ve özeti puanlayan "hakem" model.
# İkisi .env içinden değiştirilebilir.
OZET_MODELI = os.getenv("OZET_MODELI", "gemini-2.5-flash")
HAKEM_MODELI = os.getenv("HAKEM_MODELI", OZET_MODELI)

# Ücretsiz katmanda dakikada istek sınırı var; istekler arasında bekleme (saniye).
ISTEK_ARASI_BEKLEME = float(os.getenv("ISTEK_ARASI_BEKLEME", "6"))

# Tekrarlanabilirlik: aynı tohum = aynı haberler seçilir.
RASTGELE_TOHUM = 42
