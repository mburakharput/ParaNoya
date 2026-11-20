# ParaNoya 1.2.5.8 — Kaynak denetimi (20 Kasım 2026)

## Kapsam

Denetim, kullanıcı tarafından en son teslim edilmiş `ParaNoya-1.2.5.8-BelgeMerkezi-TopluGelistirme-8.zip` arşivinin kaynak kodu üzerinden yapılmıştır. İnceleme PDF/UBL belge tanıma, OCR alt süreci, çoklu dosya işleme, kullanıcı onaylı finans bağlantıları, CSV arşiv aktarımı, yedek ve Windows paketleme kodunun kaynak incelemesini kapsar. Kurulu uygulama, gerçek mali veritabanı, kullanıcı yedeği veya imzalama anahtarları kullanılmadı.

## Bu denetimde düzeltilenler

1. **Yabancı para birimi yanlış yorumlanması:** PDF satırında yalnızca `100,00 USD`, `EUR 75,00` gibi tutar çevresi para birimi bulunan durumlarda yabancı para TL gidere dönüşebiliyordu. Açık para birimi işaretleri tanınıyor; döviz toplamı otomatik TL kaydına önerilmiyor. Satır ve ayrı `Para Birimi` alanı çelişiyorsa tutar doğrulanmamış kabul ediliyor.
2. **CSV çıktısının kazara değiştirilmesi:** `export_document_archive()` artık varsayılan olarak mevcut çıktının üzerine yazmıyor. Arayüz, kullanıcı onayından sonra `overwrite=True` gönderiyor. Hedef dosya symlink ise reddediliyor. Bu bir garanti edilmiş eşzamanlı dosya kilidi değildir; aynı dizinin harici işlemlerce eşzamanlı değiştirilmesi ek OS testlerine tabidir.
3. **Belgenin okuma sırasında değişmesi:** Dosyanın ilk SHA-256'sı, ayrıştırma sonrasında tekrar denetleniyor. Değişen veya limit aşan bir belge veritabanına kaydedilmiyor. Sembolik dosya bağlantıları doğrudan yüklemede reddediliyor.
4. **Regresyon koruması:** `test_audit_round9.py` eklendi. Türkçe ve dövizli tutar biçimi, para birimi çelişkisi, CSV üzerine yazma onayı ve belge değişimi sınanıyor.

## Doğrulama

- 85 Python dosyasında sözdizimi derlemesi başarılı.
- `python -m unittest discover -p 'test_*.py' -q` ile 168 test/başlatma denemesi yapıldı; 152 test başarılı, 16 test modülü **başlatılamadı**. 16 hata bu inceleme ortamında `PySide6` ve `PyNaCl` paketlerinin bulunmamasından kaynaklanan import hatalarıdır. **Tam test paketi başarılı değildir.**
- Yeni testler dahil 18 odaklı belge testi başarılı.
- Windows arayüz, kurulum, Inno Setup, güncelleme, imza ve gerçek Tesseract OCR testleri çalıştırılmadı; sonuçları bilinmiyor.

## Doğrulama bekleyen önemli konular

- Windows üzerinde PySide6 gerçek arayüz ve kapanış/iptal akışı.
- Tesseract çalıştırılabilir dosyası, `tur`/`eng` dil verisi, Pillow ve Windows kurulumuna aktarım. Kaynak ZIP'i Tesseract ikili dosyalarını içermez.
- Farklı bankalardan ve e-Fatura sağlayıcılarından geniş PDF/UBL örnek setiyle ayrıştırma doğruluğu.
- Windows paket, imzalı manifest, kurulum ve yerinde güncelleme senaryoları; git deposundaki henüz birleştirilmemiş PR'ların entegrasyonu.
- Gerçek kullanıcı verisi olmadan büyük/bozuk PDF, ZIP/XLSX ve dosya sistemi yarış/kesinti senaryolarında uygulama kabul testleri.

## Depo / sürüm yönetimi

Bu ZIP yalnızca yerel kaynak teslimatıdır. GitHub `main` dalına veya yayın deposuna yazılmadı; PR açılmadı, kurulum EXE oluşturulmadı. GitHub `main` ile yüklenen 1.2.5.8 arşivi aynı durumda değildir. Kaynak entegrasyonu için ayrı dal ve PR kullanılmalı; dağıtım imzası kullanıcıdaki güvenilir anahtar üzerinden yapılmalıdır.

**Karar:** Bu sürüme "hiç hata kalmadı" veya "üretim için onaylandı" denilemez. Belirlenen hatalar düzeltilmiş, mevcut ortamda çalışabilen testler geçmiş; eksik bağımlılıklı ve Windows'a bağlı sınamalar açık kalmıştır.
