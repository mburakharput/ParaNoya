# Tasarım 15 — Onaylanan ParaNoya Genel Bakış eskizi

## Uygulananlar
- Referans eskiz esas alınarak sol panel 294 px yapıldı; 12 ana sayfa üç görsel gruba ayrıldı (Genel, Ödemeler ve Aile, Yönetim).
- Menü seçenekleri okunabilir yükseklik ile boşluğa göre uyarlanıyor. Çok kısa pencerelerde içerik kesilmesin diye kaydırma yalnız yedek çözüm olarak korunuyor.
- Genel Bakış'taki 5 finans kartı geniş masaüstü penceresinde **tek satır, eşit genişlik** halinde; dar ekranlarda 3+2 veya 2 sütuna geçiyor.
- Önceki yerleşimdeki artık QGridLayout sütun genişlikleri temizleniyor; kartların tek sütun halinde kalmasına yol açan düzenleme kaldırıldı.
- Hızlı işlem alanının dikey gereksiz büyümesi engellendi; İşlem Ekle ana eylem olarak belirginleştirildi.
- Grafikler / Son İşlemler / Yaklaşan Ödemeler sekmeleri ve mevcut finans verileri korunuyor; test verileri veya yapay tutarlar eklenmedi.
- Eski sol menüdeki işlevsiz “Raporlar · Yakında” düğmesi çıkarıldı; güncelleme ve tema kontrolleri korundu.

## Kabulde açık kalanlar
- PySide6 bu çalışma ortamında bulunamadığı için gerçek Windows GUI ekran görüntüsü doğrulaması yapılamadı. 920×600, 1280×720, 1440×900, 1920×1080; %100/%125/%150 DPI ile incelenmeli.
- Eskizdeki “Ayarlar” menüsü uygulamada karşılık gelen çalışan sayfa olmadığı için işlevsiz düğme olarak eklenmedi.
- Referans eskizde örnek grafik verisi var. Gerçek ParaNoya yalnızca kullanıcı finans verilerini gösterir; boş veri durumundaki yer tutucular korunmuştur.
- GitHub dal/PR veya yayın oluşturulmadı. Kurulu uygulama ve kişisel kayıtlar değiştirilmedi.
