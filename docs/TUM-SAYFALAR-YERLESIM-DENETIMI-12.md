# ParaNoya — 12 sayfalık yerleşim denetimi

Temel: kullanıcının son gönderilen **Kompakt Sekmeli Arayüz 11** ZIP'i. Bu teslimat veri tabanını ve finans hesaplama mantığını değiştirmez.

## Ortak ilke

- Sol menü kısa pencerede grup başlıklarını ve etkin olmayan Raporlar satırını gizler; 12 gerçek ana sayfayı da görünür tutmayı hedefler. Buton yüksekliği 600–654 ekranlarda 25 px, 655–929 ekranlarda 30 px, 930+ ekranda 37 px. Marka ve alt eylem düğmeleri de küçülür. Yazı ölçeklendirmesi olağanüstü büyükse içeriği kesmek yerine güvenlik amaçlı kaydırma kalır.
- Genel Bakış tek uzayan dikey belge değildir: özet kartları ve hızlı eylemler sabit üst alandadır, altındaki grafikler ve iki tablo üç ayrı sekmede görüntülenir. Kısa pencerede yardımcı açıklama ve kart dipnotları saklanır; finans değerleri saklanmaz.
- Sayfaların iç kenar boşlukları 10/8 px ve dikey aralıkları 7 px ile standartlaştırılmıştır. Yalnız gerçek içeriğin sığmadığı durumlarda sayfa kaydırılabilir; yatay kaydırma zorlanmaz.
- Sol menü ile içerik birbirinden bağımsız yerleşir. Kaydırmanın tamamen kaldırılması, yüksek DPI ve erişilebilir büyük fontlarda düğmeleri erişilemez kılacağından güvenli değildir.

## Ana sayfalar (indeks ve durum)

| İndeks | Menü | Düzen kontrolü / uygulanan yaklaşım |
|---|---|---|
| 0 | Genel Bakış | Dikey tam sayfa kaydırma kaldırıldı; özet kartları + Grafikler/Son İşlemler/Yaklaşan Ödemeler sekmeleri. |
| 1 | Banka Hesapları | Başlık–özet–liste–seçili hesap ayrıntısı; ortak marj/boşluk. İçerik çoksa kaydırma korunuyor. |
| 2 | Gelir / Gider | Başlık–özet–arama–liste; ortak marj/boşluk. |
| 3 | Aile Paylaşımı | Başlık–işlem–üye listesi; ortak marj/boşluk. |
| 4 | Transferler | Başlık–işlem–geçmiş listesi; ortak marj/boşluk. |
| 5 | Kredi Kartları | Başlık–kart/borç işlevleri–tablo; ortak marj/boşluk. Uzun içerikte güvenli kaydırma. |
| 6 | Ortak Gider Geçmişi | Başlık–düzeltme–liste; ortak marj/boşluk. |
| 7 | Ek Hesap / KMH | Başlık–KMH işlem bölümü–tablo; ortak marj/boşluk. Uzun içerikte güvenli kaydırma. |
| 8 | Aylık Ödemeler | Başlık–filtre/ödeme listeleri; ortak marj/boşluk. Uzun içerikte güvenli kaydırma. |
| 9 | Akıllı Belge Merkezi | 11. paketteki Belgeler/Önizleme/Yükleme sekmeli yapısı korunur. |
| 10 | Faturalar / Abonelikler | 11. paketteki iki sütunlu kompakt form korunur. |
| 11 | Ürünler / Garantiler | Başlık–ürün eylemleri–liste; ortak marj/boşluk. |

## Sınırlar

- Bu ortamda PySide6 yok: Windows 100/125/150% DPI ve ekran görüntüsü kabul testi yapılamadı. **Tüm çözünürlüklerde görsel kabul sağlandı şeklinde yorumlanmamalıdır.**
- 920×600 ile 1920×1080 arasında ve Windows ölçeklendirmelerinde gerçek piksel kabulü özellikle gereklidir.
- Erişilebilirlik için çok büyük metin ölçeklerinde yalnızca güvenli taşma kaydırılabilir; bu durum normal pencere boyutlarına yönelik kompakt düzenin hatası değildir.
