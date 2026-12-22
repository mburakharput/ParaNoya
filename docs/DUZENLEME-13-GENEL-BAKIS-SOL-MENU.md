# ParaNoya — Genel Bakış ve sol menü düzenlemesi (13)

Temel: Kullanıcının sağladığı 12. kaynak paketidir. Sürüm numarası değiştirilmedi (1.2.5.8).

## Yapılanlar

- Sol menüdeki 12 sayfa düğmesinin yüksekliği artık menü görünümünün kullanılabilir yüksekliğinden hesaplanıyor; geniş pencere üzerindeki büyük boş alan azaltıldı. Küçük pencere veya Windows metin ölçeklendirmesi sınırı aşarsa kaydırma bir güvenlik yedeğidir.
- Genel Bakış özet kartları geniş alanda eşit 5 sütun halinde; orta genişlikte ortalanmış 3+2, dar alanda 2 sütun halinde düzenleniyor. Kartların tümü aynı bileşendir ve finansal hesaplamalar değişmedi.
- Veri bulunmayan grafiklerin tüm kalan yüksekliği kaplaması önlendi; veri olan grafiklerde mevcut esnek yükseklik korundu.
- Sol menü stilinde aşırı iç boşluk azaltıldı ve metin boyutu aşırı küçülmeden bırakıldı.
- Eski sabit yükseklik beklentisi içeren yerleşim testi, yeni kullanılabilir-alan davranışına göre güncellendi.

## Doğrulama ve sınırlamalar

- `python -m unittest -q test_layout12_structure test_layout13_adaptive_dashboard` (11 test): başarılı.
- 89 Python dosyasının AST sözdizimi denetimi: başarılı.
- Gerçek Windows / PySide6 / yüksek DPI görsel testleri bu ortamda yapılmadı. Özellikle 920×600, 1024×768, 1440×900 ve %125–%200 ölçeklendirmede kabul testi gerekiyor.
- Kişisel veritabanı, kurulu uygulama ve imza anahtarları değiştirilmedi. GitHub'a yayın veya PR gönderilmedi.
