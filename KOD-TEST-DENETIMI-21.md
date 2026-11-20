# ParaNoya 1.2.5.8 — Kod ve test denetimi (Paket 21)

Kaynak: Önceki teslim edilen Paket 20 ZIP. Denetim sentetik/geçici test veritabanlarıyla yapılmıştır. Kurulu uygulamaya, kişisel veritabanına veya imza anahtarlarına dokunulmamıştır.

## Doğrulanmış düzeltmeler

1. **Windows paketlemede SVG eksikliği:** `ParaNoya.spec`, `assets/chevron-up.svg` dosyasını artık `assets` içine dahil eder. Önceki pakette dosya kaynakta mevcut olduğu halde kurulum paketine eklenmiyordu.
2. **Dövizli fatura güvenliği:** `document_center.approve_document_entry`, faturada açıkça TL dışı para birimi varsa manuel tutar girilmiş olsa dahi TL finans kaydı oluşturmaz.
3. **Dövizli fatura bağlantıları:** `document_relationships.link_document`, açıkça dövizli faturayı TL giderine bağlamaz. `document_invoice_tools.invoice_matches`, bu durumda TL eşleşmesi önermez. Bu koruma önceki düzeltmelerle birlikte çalışan veya sonradan düzenlenmiş belgeleri de kapsar.
4. **Güncelliğini yitirmiş test beklentileri:** `test_layout13_adaptive_dashboard.py` ve `test_layout15_reference.py` dosyaları sabit piksel sayılarını zorlamak yerine uyarlanabilir satır hesaplamasını kontrol eder. Görsel kabul testi yerine geçmez.
5. **Yeni regresyon testleri:** `test_audit_currency_install21.py`, dövizli faturanın muhasebeleştirilmemesini, bağlı gider oluşturamamasını ve SVG dosyasının Windows paketine eklenmesini sınar.

## Test sonuçları

- `python -m unittest discover -p 'test*.py' -q`: **219 test**, **16 yükleme/çalıştırma hatası**, **2 atlandı**, **0 assertion başarısızlığı**. Çalıştırılabilen 201 test geçti.
- 16 hata bu test ortamında **PySide6** ve **PyNaCl** modüllerinin kurulu olmamasından kaynaklanıyor. Bunları geçilmiş test olarak yorumlamayın.
- Yeni testler dahil 13 odaklı test başarılı.

## Henüz doğrulanmamış alanlar

- PySide6 ile gerçek Windows GUI, küçük pencere/ölçeklendirme ve grafik görünümü.
- PyNaCl ile imzalı güncelleme, Windows kurulum, yardımcı süreç, yayın ve geri alma akışı.
- Gerçek Tesseract OCR, Windows paketinin imzalanması ve kurulu kullanıcı ortamında çalışma.

## Teslimat durumu

Bu paket kaynak denetimi ve düzeltilmiş geliştirme kaynağıdır. Üretime hazır/sıfır hatalı olduğu iddia edilmez. GitHub `main` veya yayın deposuna yazılmadı. GitHub'daki açık PR zinciri ile bu ZIP'in farkları birleştirme öncesinde ayrı değerlendirilmelidir.
