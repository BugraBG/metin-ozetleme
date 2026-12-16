# En kötü özetler

## Zero-shot: en düşük ROUGE-1 (0.011)

**Haber:** 2021'de teknoloji sektöründe neler bekleniyor?

**Referans:** Önümüzdeki yıl teknoloji devleri için yetkililerin daha çok kural getirmesiyle zor geçebilir.

**Model özeti (175 kelime):** Metnin özeti şu şekildedir:

* **Büyük Teknoloji Şirketlerine Yaptırımlar:** ABD ve Avrupa’da yetkililer, tekel oluşturmakla ve rekabeti engellemekle suçlanan Facebook, Amazon, Apple ve Google (Alphabet) gibi dev teknoloji şirketlerine karşı yeni yasa tasarıları, soruşturmalar ve denetim mekanizmaları devreye sokmaktadır.
* **Havacılık ve Uzayda Çevreci Teknolojiler:** Pandemiden olumsuz etkilenen havacılık sektörü Ar-Ge çalışmalarına devam etmektedir. Airbus hidrojenli uçak tasarımları ve yeni insansız hava aracı projeleri geliştirirken, Rolls-Royce ise hız rekoru kırmayı hedefleyen tamamen elektrikli bir uçak tanıtımına hazırlanmaktadır.
* **Perakende Sektöründe Değişim:** Online alışverişin artmasıyla birlikte perakende sektöründe de yenilikler beklenmektedir. Amazon’un akıllı kameralar ve yapay zeka kullanan kasasız mağaza sayısını ABD'nin ardından İngiltere'de de artırması planlanmaktadır.
* **Evden Çalışma Teknolojileri:** Birçok şirket kalıcı olarak evden çalışma modeline geçerken, bu durum güvenlik yazılımları ile iş birliği ve ortak proje geliştirme imkanı sunan (Miro, Mural gibi) dijital araçlara olan talebi artırmıştır.
* **Otonom Araç Gelişmeleri:** Sürücüsüz araç teknolojilerinde Waymo, ABD’de halka açık tam otonom servislerini genişletirken; Cruise ve AutoX gibi şirketler de testlerine devam etmektedir. Öte yandan Uber, sürücüsüz araç birimini Aurora Technologies’e satmıştır.

**Hakem:** sadakat 5, kapsam 5. Özet, haber metnindeki tüm ana başlıkları eksiksiz, doğru ve akıcı bir şekilde özetlemiştir.

## Few-shot: en düşük ROUGE-1 (0.000)

**Haber:** Ankara saldırısı: 'Anormal olan 102 kurbanın yuhalanması'

**Referans:** "Bizler normaliz. Normal olmayanlar 102 yurttaşını yuhalayanlar."

**Model özeti (31 kelime):** Ankara'daki 10 Ekim saldırısından yaralı olarak kurtulan eski sendika başkanı Yunus Akıl ve eşi Deniz Akıl, yaşadıkları fiziksel ve psikolojik travmaları, kaybettikleri yakınlarını ve saldırı sonrasında toplumda gördükleri tepkileri anlatıyor.

**Hakem:** sadakat 5, kapsam 5. Özet, metindeki ana olayları ve kişileri doğru, akıcı ve eksiksiz bir şekilde yansıtmaktadır.

## Yapılandırılmış: en düşük ROUGE-1 (0.000)

**Haber:** Ankara saldırısı: 'Anormal olan 102 kurbanın yuhalanması'

**Referans:** "Bizler normaliz. Normal olmayanlar 102 yurttaşını yuhalayanlar."

**Model özeti (25 kelime):** Ankara'daki 10 Ekim saldırısında yaralanan eski BTS Genel Başkanı Yunus Akıl'ın tedavisi evinde sürerken, çantası ve içindeki metal kalem sayesinde ölümden döndüğü belirtildi.

**Hakem:** sadakat 5, kapsam 4. Özet, metindeki temel bilgileri doğru ve akıcı bir şekilde aktarmakla birlikte, eşi Deniz Akıl ve kaybedilen çocukla ilgili detayları dışarıda bıraktığı için kapsam puanı dörttür.

## Hakemin sadakat < 5 veya kapsam < 4 verdiği özetler (8 adet)

- **Few-shot** · Trump: BM'deki Kudüs oylamasında bize karşı oy verenlere yardımı kesebiliriz · sadakat 4, kapsam 3: Özet ana konuyu doğru yansıtsa da Trump'ın yardımları kesme tehdidini metne kıyasla biraz farklı yorumlamıştır.
- **Zero-shot** · Premier Lig'de haftasonunun satırbaşları · sadakat 4, kapsam 5: Özet genel olarak metne sadık ve kapsamlıdır, ancak Manchester City'nin yenildiği rakip metinde Leicester City iken özette yanlışlıkla Stoke City olarak belirtilmesi sadakati hafifçe düşürmüştür.
- **Yapılandırılmış** · Venezuela'da tartışmalı kurucu meclis açıldı · sadakat 5, kapsam 3: Özet metne tamamen sadık ve akıcıdır, ancak haberin diğer önemli detaylarını (meclis başkanı, uluslararası tepkiler vb.) içermediği için kapsamı sınırlıdır.
- **Few-shot** · Ukrayna'da isyan: AB'den yaptırım kararı çıktı · sadakat 5, kapsam 3: Özet metne tamamen sadık ve akıcıdır, ancak haberdeki diğer önemli olayları (çatışmalar, lider görüşmeleri vb.) içermediği için kapsamı sınırlıdır.
- **Yapılandırılmış** · Ukrayna'da isyan: AB'den yaptırım kararı çıktı · sadakat 5, kapsam 3: Özet metindeki bilgilere tamamen sadık, akıcı ve kısa bir şekilde yazılmıştır ancak haberin sadece tek bir ana detayını kapsadığı için kapsam puanı orta düzeydedir.
- **Few-shot** · Economist: Gülen mi Erdoğan mı? Kim galip gelecek? · sadakat 5, kapsam 3: Özet tamamen metne dayanmakta ve akıcıdır, ancak haberin ana hatlarını ve detaylarını eksik bırakacak kadar kısadır.
- **Yapılandırılmış** · Economist: Gülen mi Erdoğan mı? Kim galip gelecek? · sadakat 5, kapsam 3: Özet tamamen metne sadık ve akıcıdır, ancak metnin çok büyük kısmındaki ayrıntıları dışarıda bıraktığı için kapsamı sınırlıdır.
- **Yapılandırılmış** · DERGİ - Neden bazı tatlar kimine lezzetli, kimine iğrenç gelir? · sadakat 5, kapsam 3: Özet tamamen metne sadık ve akıcıdır ancak metnin ana fikrini verse de detayların çoğunu dışarıda bıraktığı için kapsamı sınırlıdır.