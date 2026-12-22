# ParaNoya 1.2.5.8 — yerleşim düzeltmesi 11

Bu değişiklik eski sürümün yalnızca kaydırma ekleyen yaklaşımından farklıdır:

- Akıllı Belge Merkezi artık 3 sekmeden oluşur: Belgeler, Önizleme ve Bağlantılar, Yükleme ve Yedek. Arşiv tablosuyla önizleme tablosu aynı anda pencerenin yüksekliğini tüketmez. Belge seçimi ve ilişkilendirme işlevleri korunmuştur.
- Faturalar / Abonelikler formunun 6 dikey satırı 2 sütun x 3 satır hâline getirilmiştir. Form ve tablo boyutları küçültülmüştür.
- Ortak büyük minimum tablo yükseklikleri azaltılmış, dış çerçeve boşlukları daraltılmıştır. Menü üst kaydırma konumu başlangıçta sıfırlanır.
- Diğer sayfalardaki mevcut taşma kaydırması, düşük çözünürlük/yüksek DPI veya çok uzun içerikte alan kaybı olmaması için korunmuştur.

**Sınırlar:** PySide6 bu çalıştırma ortamında mevcut olmadığından Windows ekran görünümü ve tüm ekran boyutları doğrulanamadı. 920×600, 1024×768, 1280×720, 1440×900, 1920×1080 ve %125/%150 Windows DPI ile görsel kabul gerekir. Yeni arayüzdeki sekmeler eski tek sayfalı düzenin yerini alır; bu bilinçli bir UX değişikliğidir.

**Doğrulama:** 6/6 yeni yerleşim yapısı kontrolü başarılı; 85 Python dosyası derlenebilir. Bağımsız testler çalışırken PySide6/PyNaCl bağımlı test modülleri yüklenemiyor. Gerçek finans verisi kullanılmadı.
