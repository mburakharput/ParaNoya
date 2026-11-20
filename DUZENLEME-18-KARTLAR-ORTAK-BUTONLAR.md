# Düzenleme 18 — Kredi Kartları ve ortak düğme standardı

## Kredi Kartları
- Kart özetleri ve birincil işlemler üstte kalır.
- `Kartlarım ve Ayrıntılar` ve `Yaklaşan Taksitler` içerikleri iki sekmeye ayrılır; iki büyük tablo aynı dikey sayfayı uzatmaz.
- Kart listesi, seçili kart ayrıntıları, kart düzenleme/arşivleme/geri yükleme ve taksit tablosu işlevleri korunur.
- Kart sayfasının kenar ve blok boşlukları azaltılır.

## Ortak düğme sistemi
- Ana pencerenin tüm mevcut içerik işlem düğmeleri oluşturulduktan sonra 40 px yükseklik ve 18 px simge ölçüsü alır.
- Düğmelerin köşe yarıçapı 9 px, yatay iç boşluğu 12 px ve yazı boyutu 12 px olarak tanımlanır.
- Anlamsal renk vurguları korunur: ana işlemler turkuaz, yardımcı işlemler nötr, sol gezinme ayrı sınıftır.
- Düğme genişliği uzun Türkçe metinlere göre esnek kalır; aynı sabit genişlik tüm metinleri keserdi.
- Sol menü, pencere yüksekliğine göre uyarlanan mevcut özel düzenini korur.

## Test kapsamı ve kalan kontrol
- Python sözdizimi ve kaynak yapısı kontrol edildi; örnek verilerle finans regresyonu çalıştırıldı.
- Bu ortamda PySide6 bulunmadığından ekran görüntüsüyle gerçek Windows kabul testi **yapılmadı**.
- Özellikle 920×600 / 1024×768 / 1440×900 / 1920×1080 ve %100–%150 ölçeklerde test edilmelidir.
- Gerçek kullanıcı veritabanı, kurulu uygulama ve GitHub yayınları değiştirilmedi.
