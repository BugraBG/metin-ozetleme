# Haber bazında karşılaştırma (ROUGE-1)

Toplam 30 haber. Her satırda: A tekniği kaç haberde B'den yüksek / eşit / düşük ROUGE-1 aldı.

| A | B | A daha iyi | Eşit | B daha iyi |
|---|---|---|---|---|
| Few-shot | Zero-shot | 26 | 0 | 4 |
| Yapılandırılmış | Zero-shot | 26 | 0 | 4 |
| Few-shot | Yapılandırılmış | 18 | 1 | 11 |

## Teknik başına ROUGE-1 dağılımı

| Teknik | Ortalama | Std. sapma | En düşük | En yüksek |
|---|---|---|---|---|
| Zero-shot | 0.113 | 0.063 | 0.011 | 0.244 |
| Few-shot | 0.251 | 0.161 | 0.000 | 0.792 |
| Yapılandırılmış | 0.205 | 0.112 | 0.000 | 0.383 |