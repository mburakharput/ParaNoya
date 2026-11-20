# ParaNoya — Modern Arayüz / SVG Simge Çalışması (Paket 16)

## Referans
Kullanıcının onayladığı Genel Bakış tasarım eskizi ve 15. paketin gerçek Windows ekran görüntüsü esas alınmıştır.

## Kaynakta uygulananlar
- Fonttan çizilen bozuk/dar Unicode işaretleri yerine 25 yerel SVG simge ve `ui_icons.py` QtSvg çizicisi kullanılır.
- Tüm 12 ana sol menü öğesi aynı 21 px çizgisel simge standardını kullanır.
- Aktif menü arka planı ve simge rengi vurgulanır; menü grup başlıkları ve boşluklar düzenlenir.
- Genel Bakış'ın beş finans özet kartı artık renkli gerçek simge, başlık ve değerden oluşur; 5 sütunlu geniş ekran düzeni korunur.
- Hızlı işlemler dört simgeli düğmeye dönüştürüldü; mevcut callback'ler değişmedi.
- Grafik başlıklarında, sekmelerde ve arama çubuğunda SVG simgeler kullanılır.
- Eski Unicode eylem ön eklerinden tanınanlar, diğer sayfalardaki düğmelerde gerçek simgeye dönüştürülür.
- Tema değişikliğinde ikon renkleri güncellenir.
- PyInstaller `.spec` içine `assets/ui_icons` klasörü eklendi.

## Doğrulama
- 25 SVG kaynak dosyası XML olarak ayrıştırıldı.
- 23 yerleşim/simge yapısal testi başarılı.
- 34 bağımsız finans/belge testi başarılı.
- Kaynak Python dosyalarında compileall başarılı.
- Windows üzerinde PySide6 arayüzü ve 920x600, 1024x768, 1440x900, yüksek DPI ekran görüntüleri bu ortamda doğrulanamadı; PySide6 paketi ağ erişimi olmadığı için kurulamadı.
- Onaylanmış eskiz görselindeki örnek finans grafikleri **gerçek kullanıcı verisi değildir**; uygulamada sahte veri gösterilmez. Grafikler mevcut gerçek finans kayıtlarına bağlı kalır.

## Veri ve dağıtım
- Gerçek finans veritabanı, kurulu uygulama, imza anahtarı veya yayın değiştirilmedi.
- Bu kaynak ZIP'i kullanıcı kabulüne sunulur; GitHub'a PR/yayın açılmadı.
