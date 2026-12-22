# ParaNoya — Tüm Menüler İçin Duyarlı Kaydırma Düzenlemesi

Temel: ParaNoya 1.2.5.8 Kaynak Denetim Düzeltmeleri 9.

## Değişiklikler

- 12 ana sayfanın içerik alanı kaydırılabilir hale ortak bir kurala bağlandı. Pencere küçüldüğünde içerikler sıkışıp kesilmek yerine kaydırılıyor.
- Sabit 530–940 px sayfa yüksekliklerine bağlı kalma kaldırıldı; kontrol ve form alanlarının gerçek minimum boyutu kullanılıyor.
- Faturalar/Abonelikler sayfasında 930 px sayfa ve 425 px form sabiti kaldırıldı. Alanlar gerçek boyutlarını koruyor.
- Belge Merkezi filtreleri dar pencerelerde yatay taşmayı önlemek amacıyla iki sütun/üç sıra olarak düzenlendi.
- Tablolarda kaydırılacak başka satır kalmadığında fare tekerleği olayının üst sayfaya ulaşması sağlandı.
- Sol menü kaydırılabilir ve alt güncelleme/tema düğmeleri menüden bağımsız kalır.
- Ana içerik kaydırma çubukları tüm sayfalarda tema uyumlu ve daha görünür hale getirildi.
- Farklı bir menüye geçişte yeni sayfa en üstten başlar; aynı sayfa içinde veri yenilenirken kaydırma konumu değiştirilmez.
- Kaydırma testleri `test_responsive_pages.py` ve bağımlılıksız kaynak bütünlüğü testleri `test_responsive_source.py` altında eklendi.

## Kontrol

- Python sözdizimi: başarılı.
- Bağımsız test denemeleri: 159 çalıştırma; 156 başarılı, 2 atlandı, 1 PySide6 eksikliği kaynaklı hata.
- Ek 15 test modülü bu ortamda PySide6/PyNaCl kurulamadığı için içe aktarılamadı.
- PySide6 mevcut Windows cihazda aşağıdaki boyutlarda canlı arayüz kontrolü yapılmalı: 920x600, 1024x768, 1280x720, 1440x900, 1920x1080; %100/%125/%150 ölçek, açık/koyu tema.
- Belge Merkezi ve Faturalar/Abonelikler ekranlarında en alt eylem düğmelerinin fare tekerleği ve dikey çubukla ulaşılabilirliği özellikle doğrulanmalı.

## Güvenlik

Finans, DB, OCR ve imzalı güncelleme mantığı değiştirilmedi. Gerçek finans kaydı veya kurulu uygulama üzerinde yazma işlemi yapılmadı. GitHub main veya yayın deposunda değişiklik yok.
