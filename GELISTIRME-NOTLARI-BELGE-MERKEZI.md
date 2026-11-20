# ParaNoya — Belge Merkezi geliştirme geçmişi (paketler 1–8)

Bu metin önceki geliştirme notlarını kayıp olmadan tek dosyada toplar.


---

## Kaynak not: GELISTIRME-NOTLARI-4.md

# ParaNoya 1.2.5.8 — Belge Merkezi toplu geliştirme, tur 4

Bu paket bir önceki `ParaNoya-1.2.5.8-BelgeMerkezi-TopluGelistirme-Devam.zip` kaynak paketinin üzerine geliştirilmiştir; **kurulum veya imzalı yayın değildir**.

## Tamamlananlar

- `document_center.py`: Türkçe metin tabanlı faturalarda **Belge No / Fatura No / Düzenleme Tarihi / Vergiler Dahil Toplam Tutar / ETTN / Para Birimi** alanlarının muhafazakâr biçimde ayrıştırılması; ISO tarih, geçersiz tarih ve ETTN doğrulaması; TL dışı açık para birimlerinde tutar önerisinin engellenmesi. Gerçek ödeme varlığı varsayılmaz.
- `document_invoice_tools.py`: aynı tutarlı, aynı profildeki giderlerin tarih yakınlığı ve satıcı-açıklama uyumuna göre sıralanması. **Öneri dışında hiçbir veri yazılmaz**; otomatik bağlama yapılmaz.
- `ailefinans.py`: belge türü ve durum filtreleri; uzun belge işlem düğmelerinin daha kompakt iki satıra ayrılması.
- `test_document_round4.py`: sentetik örneklerle metin varyasyonları, döviz/tarih güvenliği, eşleştirme sıralaması, profil ayrımı, sınır ve defterin salt-okunur kalması testleri.

## Testler

- `python -m unittest test_document_round4 test_invoice_ubl test_invoice_archive_extensions test_document_relationships -q`: **25 test başarılı**.
- Bağımlılığı olmayan 15 modülün test grubu: **55 test başarılı** (yeni 7 test dahildir).
- `python -m compileall -q .`: başarılı.
- Bütün testleri çalıştırmaya girişildi; bu Linux ortamında `PySide6` ve `nacl` (PyNaCl) kurulu olmadığından GUI/güncelleme bağımlı modüller yüklenemedi. Dolayısıyla Windows GUI, paketleme, uçtan uca CI testleri **henüz doğrulanmadı**.

## Korunan sınırlar

Özel anahtar, gerçek banka kaydı ve kullanıcı veri klasörü kullanılmadı. Kurulu ParaNoya, kullanıcı veritabanı ve GitHub yayınları değiştirilmedi. `main` dalına yazılmadı. Yeni geliştirmeler kullanıcı onayı olmadan gider/borç oluşturmaz.

## Sonraki kontroller

Windows üzerinde 920×600 ve 1280×800 açık/koyu tema ölçülerinde sayfanın taşmaması; büyük arşivlerin filtre hızı; gerçek (anonimleştirilmiş) PDF örnekleriyle çoklu şablon doğrulaması; PySide6/PyNaCl kurulu ortamda tam test ve CI.


---

## Kaynak not: GELISTIRME-NOTLARI-5.md

# ParaNoya Belge Merkezi — Toplu geliştirme 5 (2026-11-19)

Temel: Kullanıcının teslim ettiği 4. toplu geliştirme ZIP'i. Kaynak sürümü 1.2.5.8 korunmuştur; yeni yayımlanmış sürüm değildir.

## Yeni özellikler

- Belge arşivinde bağlantı sayısı sütunu, bağlı/bağlantısız filtreleri ve görünür kayıt sayacı.
- Fatura önizlemesinde kullanıcı onaylı mevcut gider/ürün/abonelik bağlantılarını gösterme.
- Ürün ve abonelik ilişkileri için **yalnız öneri** sunan, profile ait kayıtlar üzerinde salt-okunur aday listesi.
- Mevcut gidere bağlantı seçim ekranında tarih/açıklama eşleştirme sıralaması ve inceleme etiketi.
- Fatura bağlantısı oluşturulup kaldırıldıktan veya faturanın bilgileri düzeltildikten sonra listede seçili belgeyi koruma ve bağlantıları yenileme.
- Beş sentetik veritabanı testi: profil ayrımı, tutar uyumu, ürün/abonelik önerileri, veri yazmama, bağlantı sayısı.

## Güvenlik ve sınırlar

- Bu değişiklikler yeni finans kaydı, ödeme veya otomatik bağlantı oluşturmaz.
- Herhangi bir kişisel finans veritabanı, cihaz yedeği veya imza anahtarı kullanılmadı.
- PDF metin çıkarma ile UBL-TR çözücü, önceki paketteki kapsamındadır; OCR henüz yoktur.
- Gerçek Windows/PySide6 arayüzü ve imzalı Windows kurulum/CI testi bu ortamda doğrulanmadı.
- Kaynak ile GitHub PR #5 karşılaştırılarak ileride ayrı geliştirme dalı ve PR açılmalı; main veya dağıtım deposuna yazılmadı.

## Test

- 48 belge odaklı otomatik test başarılı.
- Tam keşif: 159 test/başlatma denemesi, 16 bağımlılık kaynaklı modül yükleme hatası (PySide6/PyNaCl).
- Bağımlılık gerektirmeyen modüllerin ek çalışması: 144 deneme, 143 başarılı ve PySide6 isteyen 1 arayüz testi açılamadı.
- `python -m compileall -q .` başarılı.


---

## Kaynak not: GELISTIRME-NOTLARI-6.md

# ParaNoya — Belge Merkezi, geliştirme paketi 6

Temel: Önceki **5. toplu geliştirme ZIP'inin** kaynak kodu. Uygulama içi sürüm numarası **1.2.5.8** olarak bırakıldı; bu bir imzalı/yayımlanmış sürüm değildir.

## Bu pakette eklenenler

- **İsteğe bağlı yerel OCR**: Belge alım penceresinden açıkça işaretlendiğinde, metin katmanı bulunmayan PDF'lerin yalnızca ilk üç sayfasında ve PNG/JPG görsellerinde Tesseract kullanılır. Çevrim içi gönderim yoktur. OCR için kullanıcının cihazında Tesseract uygulaması ve Türkçe (`tur`) dil paketi gereklidir; görüntü dosyası doğrulaması için Pillow da gereklidir. Tesseract otomatik indirilmez veya kurulmaz.
- **Kaynak sınırları**: Tek belge en fazla 15 MB; görsel/OCR sayfası piksel sınırı; PDF OCR en fazla üç sayfa; OCR süresi dosya başına sınırlı. OCR sonuçları da yalnız öneridir ve finans kaydı onaya tabidir.
- **Sürükle-bırak ve ortak toplu dosya seçimi**: Yerel klasör/dosya sürükleme; dosya seçimi ve klasör seçimi aynı seçim korumalarını kullanır. 500 dosya sınırı, alt klasörleri taramama, sembolik bağlantıları atlama ve aynı yerel yolun tekrarını temizleme.
- **Daha kompakt arayüz**: Önizleme araçları iki sütunlu düzene alındı. Önceki ayrı onay/bağlantı akışları korunur.
- **Daha zengin arşiv araması**: Görünen liste alanlarının yanında profil kapsamındaki fatura satıcısı, ETTN, fatura numarası, tarihi, para birimi ve tutar da aranır.
- **Gelişmiş Türkçe PDF etiketleri**: Özellikle e-Arşiv fatura numarası, vergiler dahil tutar ve satıcı unvanına ilişkin ilave yazım varyasyonları.
- **İptal bildirimi**: Tamamlanan belgelerin korunduğu, kalan dosyaların ise işlem iptaliyle alınmayacağı belirtilir.

## Korunan kurallar

- Belge yükleme hiçbir zaman otomatik gider/gelir yaratmaz; finans ve belge bağlantıları kullanıcı onayına bağlıdır.
- Kişisel veritabanı, mevcut kurulum, imza anahtarı, yedek ve GitHub sürümleri değiştirilmedi.
- OCR opt-in ve tamamen yerel çalışır; bulut API'si veya internet erişimi gerekmez.
- Kaynak 1.2.5.8 olarak kalır; yeni sürüm numarası ve imzalı kurulum yayın kararı sonradan verilir.

## Ertelenen doğrulama

Kullanıcının isteği üzerine kapsamlı unittest, PySide6 Windows GUI, OCR cihaz kurulumu, Inno Setup, merkezi yayın ve CI kabul testleri **bu teslimat kapsamında yapılmadı**. Sadece sözdizimi/derlenebilirlik denetimi ve ZIP biçimi denetimi yapılır. Bu nedenle bu paket üretim onaylı veya test edilmiş kararlı sürüm olarak nitelendirilmez.

## OCR kurulumu (isteğe bağlı)

Tesseract OCR sistemde PATH üzerinde erişilebilir olmalı ve `tur` ile `eng` dil paketleri kurulu olmalıdır. Görsellerin piksel doğrulaması için ortamda `Pillow` gerekir. Bu bağımlılıklar mevcut kurulum EXE'sine eklenmemiştir; uygulama OCR işaretlenmediğinde mevcut PDF/XML/CSV/Excel akışıyla devam eder.


---

## Kaynak not: GELISTIRME-NOTLARI-7.md

# ParaNoya — Belge Merkezi toplu geliştirme 7

Önceki 6. paket temel alınmıştır. Bu pakette yerel OCR çalışırken **İptal** seçildiğinde Tesseract alt süreci durdurulur ve geçici dosyalar temizlenir. İptal edilmiş belge hatalı dosya diye kaydedilmez; bitmiş belgeler korunur. OCR açılışında Tesseract `tur`/`eng` dil paketleri ve Pillow eksikliği kullanıcıya önceden bildirilir. CSV arşiv dışa aktarımında mevcut dosyanın üzerine yazmak için açık onay gerekir.

OCR çevrimdışı çalışır; otomatik finans kaydı yoktur. Kullanıcı veritabanı ve cihaz kurulumu değiştirilmemiştir. Windows GUI / tam testler kullanıcı isteğiyle ertelenmiştir; teslimat üretim onaylı değildir.


---

## Kaynak not: GELISTIRME-NOTLARI-8.md

# ParaNoya — Belge Merkezi 8. geliştirme paketi

Bu paket 7. toplu geliştirme ZIP'ini temel alır. Kişisel veritabanına, kurulu programa veya imza anahtarlarına dokunulmadı.

## Uygulananlar

- OCR artık metin katmanı olan sayfaları yeniden taramaz; karma (dijital/taranmış) PDF'lerde metin katmanı zayıf sayfaları **ilk 25 sayfayla sınırlı** olarak işler.
- Sayfa başına zaman, piksel ve toplam metin sınırları korunur; iptal sırasında OCR alt süreci durdurulur.
- PyInstaller bağımlılıklarına Pillow eklendi; bu, Tesseract exe'sini veya dil dosyalarını otomatik sağlamaz.
- Derleme sırasında `packaging/ocr-runtime/` altında kullanıcı tarafından sağlanan tam `tesseract.exe`, `tessdata/tur.traineddata`, `tessdata/eng.traineddata` bulunursa paket çıktısına kopyalanır. Kaynak deposuna bu ikili dosyalar eklenmez. Kopyalama yalnız yerel derleme sırasında yapılır.
- Uygulama önce yanında bulunan `ocr-runtime/tesseract.exe` dosyasını, yoksa PATH'te kurulu Tesseract'ı arar. Ağ erişimi yoktur.
- OCR seçeneğinde 25 sayfa sınırı görünür.

## Bilinmesi gerekenler

25 sayfayı aşan PDF'lerde sonraki sayfalar işlenmez; bu sınır güvenlik ve kaynak tüketimi için bilinçlidir. Tesseract lisansı ve paketleme hakkı kullanıcı tarafından kontrol edilmelidir. OCR motorunun mevcut olmadığı Windows cihazlarda OCR seçeneği çalışmaz. Testler ve gerçek Windows paketleme doğrulaması kullanıcı isteğiyle ertelenmiştir.


---

## Kaynak not: GELISTIRME-NOTLARI-InvoiceArchive.md

# InvoiceArchive'dan ParaNoya'ya — ilk kaynak geliştirme paketi

Temel: Kullanıcının sağladığı `ParaNoya-kaynak(1).zip` (1.2.5.8). Bu paket yeni kurulum/yayın değildir.

## Yapılanlar

- Fatura metin çözümleyicisindeki `total` alanını güvenli biçimde **kuruş** sayısına çevirdi. GUI'nin mevcut `/100` dönüşümü ile aynı tip kullanılır.
- Yalnız `invoice` türünde UBL XML belgesi alır; XML'den numara, ETTN, tarih, satıcı, ödenecek toplam ve para birimi okur.
- DTD/ENTITY içeren XML'leri, fatura kökü olmayan XML'leri ve TL dışı tutarların otomatik aktarımını reddeder/uyarır. UBL okuma işlemi tek başına gider veya ödeme oluşturmaz.
- Çoklu belge seçiminde dosyalar arka plan iş parçacığında, GUI'den bağımsız SQLite bağlantısıyla işlenir. İlerleme ve iptal sunulur; hata veren dosyalar diğer dosyaların alınmasını engellemez.
- Belge alındığında finans kaydı açılışını kaldırdı. Gelir/gider kaydı yalnız kullanıcı `Seçili Belgeden Gelir / Gider Oluştur` işlemini ayrıca seçince yapılır.
- Sentetik örneklerle 5 yeni UBL/fatura regresyon testi eklendi.

## Doğrulama

- `python -m unittest test_invoice_ubl test_documents test_document_posting test_reconciliation_backup test_financial_amounts -q`: **29 test başarılı**.
- `python -m py_compile ailefinans.py document_center.py test_invoice_ubl.py`: başarılı.
- Tüm `test_*.py` testleri ortamda PySide6 ve PyNaCl eksik olduğu için tamamlanamadı. Windows GUI etkileşimi ve kurulum testleri ayrıca yapılmalı.
- Kişisel veri, gerçek veritabanı, kurulu uygulama veya özel imza anahtarı kullanılmadı.

## Sonraki öncelikler

1. Yüklenen faturalarda ETTN'nin başka içerikteki belgelerde aynı olması halinde kullanıcıya çakışma sunan profil-özel indeks ve güvenli migration.
2. Klasör seçme ve belge türünü dosya başına belirleme; UBL-TR ve farklı PDF düzenleri için daha kapsamlı örnek-fixture testleri.
3. Tutar/tarih/açıklama üzerinden kesin ve olası eşleşme ayrımı, mevcut harcama ve aboneliğe bağlama akışı.
4. Liste filtreleri, kullanıcı düzeltmeleri, Excel/CSV dışa aktarma, belge arşiv yönetimi.
5. Tam Windows CI doğrulaması ve ayrı geliştirme dalı/PR. Main veya merkezi yayın üzerinde değişiklik yapılmadı.

## İkinci toplu geliştirme paketi (19 Kasım 2026)

Bu paket bir önceki ilk geliştirme paketinin üzerine hazırlanmıştır; 1.2.5.8'deki kurulum, güncelleme ve finans verisi güvenliği kodları korunmuştur.

- **ETTN mükerrerlik:** UBL XML faturanın ETTN'si standart UUID olarak doğrulanır. Aynı profilde aynı ETTN ve eşleşen fatura alanları bulunan farklı içerikli XML ikinci kez kaydedilmez. Aynı ETTN'de farklı tutar/numara/tarih/satıcı varsa işlem `ETTN çakışması` hatasıyla durur. Farklı profiller birbirinden ayrıdır. Mevcut veritabanı şeması değiştirilmez.
- **UBL doğrulama:** Resmi UBL Invoice-2 kök adı kontrol edilir; geçersiz tarih ve UUID alanları kayda doğrulanmış bilgi olarak girmez. Okuma finans hareketi üretmez.
- **Klasör yükleme:** Akıllı Belge Merkezi'ne `Klasör Seç` düğmesi eklendi. Yalnız seçilen klasörün desteklenen dosyalarını alır; alt klasörleri ve başka biçimleri taramaz. Bir seferde en fazla 500 dosya. XML dosyaları daima fatura türünde işlenir. Dosyalar mevcut bağımsız veritabanı bağlantılı iş parçacığında alınır; ana arayüz bloke edilmez.
- **Arşiv arama ve fatura önizleme:** Belge listesine dosya/tür/durum araması, fatura için numara, ETTN, satıcı, tarih, tutar ve döviz cinsini gösteren satır önizlemesi eklendi.
- **Finansal adaylar:** `document_invoice_tools.invoice_matches()` yalnız aynı profildeki aynı tutarlı *gider* kayıtlarını öneri olarak listeler; tarih/satıcı açıklaması uygunluğunu bildirir. Bu özellik hiçbir kaydı otomatik bağlamaz veya oluşturmaz. Arayüzde `Fatura Eşleşmelerini Göster` düğmesi vardır.
- **CSV arşiv dışa aktarma:** Dosya adı, fatura numarası, satıcı, tarih, tutar gibi özet alanlar UTF-8 CSV'ye çıkar; belge ham metni dışa aktarılmaz. Formül hücresi enjeksiyonuna karşı koruma ve geçici dosyada yazıp atomik değiştirme bulunur. Dışa aktarılan dosyanın güvenli saklanması kullanıcıya aittir.
- **Testler:** `test_invoice_archive_extensions.py` içinde 6 yeni sentetik test eklendi. Birlikte 35 belge/finans hedefli test geçti. İlgisiz PySide6/PyNaCl bağımlı modüller ve PySide6 gerektiren bir audit arayüz testi dışındaki 118 mevcut test başarılı. Tüm testleri çalıştırma girişimi 140 testte 16 `ModuleNotFoundError` hatası verdi (PySide6/PyNaCl yok). Gerçek Windows GUI, paketleme ve kurulum testi henüz yapılmadı.

**Sınırlar:** Farklı PDF düzenleri için evrensel çıkarım, OCR, otomatik abonelik/ürün eşleştirmesi ve gerçek finans işlemine ilişkilendirme GUI akışı bu pakette tamamlanmadı. Mevcut kayıtlarla eşleştirme şimdilik yalnızca *okunur öneri* sunar. Kaynak kodun tam Windows testleri yapılmadan gerçek finans verileri üzerinde kullanılmaması önerilir.

**GitHub durumu:** Yüklenen ZIP kaynak olarak esas alındı. `main`, PR'lar, ortak yayın deposu ve mevcut cihazdaki gerçek veri klasörleri değiştirilmedi.

## Üçüncü toplu geliştirme paketi (19 Kasım 2026)

Bu arşiv önceki iki belge geliştirme paketinin tamamını içerir ve kullanıcı tarafından
sağlanan 1.2.5.8 kaynağı üzerine oluşturulmuştur.

- `document_relationships.py`: Faturayı **önceden mevcut** gider, ürün/garanti veya
  düzenli fatura/abonelik kaydıyla kullanıcı onayından sonra ilişkilendirir.
  Bağlantı oluşturmak veya kaldırmak hiçbir finansal işlem, ödeme veya ürün oluşturmaz;
  bakiye, borç veya abonelik ödeme durumu değiştirilmez.
- Gider bağlantısı yalnız aynı profildeki, tutarı fatura toplamıyla aynı olan gider için
  mümkündür. Başka belgeyle bağlı bir giderin tekrar eşleştirilmesi engellenir.
  Diğer türlerde profil sınırı kontrol edilir.
- Fatura alanları (satıcı, numara, tarih, TL toplamı) **bekleyen ve bağlantısız**
  belgeler için elle düzeltilebilir. ETTN, dosya hash'i ve özgün dosya değişmez.
  Değişiklikler `document_correction_audit` tablosunda önce/sonra saklanır.
- Akıllı Belge Merkezi'ne üç işlem eklendi: `Fatura Bilgilerini Düzelt`,
  `Mevcut Kayda Bağla`, `Belge Bağlantısını Kaldır`. Son iki işlemde onay istenir.
  İkinci bir finans kaydı oluşturulmaz.
- `document_connections` ve `document_correction_audit` tabloları mevcut SQLite
  veritabanına eklenir; önceki finans tabloları ve belgeler korunur.
- `test_document_relationships.py`: 7 yeni sentetik test; bağlantı, farklı profiller,
  tutar çakışması, çift ilişkilendirme, değişiklik denetimi, geri alma ve bakiyenin
  korunması senaryolarını kapsar.

Doğrulama: 36 ilgili belge testi ve PySide6/PyNaCl gerektirmeyen **131** test başarılı.
Tam test taraması 147 test çalıştırdı; 16 modül/arayüz testi bağımlılık eksikliği
nedeniyle çalıştırılamadı (15 modül içe aktarma hatası, bir PySide6 kullanan test).
`python -m py_compile` denetimi yeni modül ve `ailefinans.py` için başarılı.

**Henüz doğrulanmayanlar:** Gerçek Windows/PySide6 ekran testi, Inno Setup oluşturma,
güncelleme, gerçek yedekten geri yükleme ve gerçek kullanıcı finans verisiyle çalışma.
Kurulu uygulamaya ve kişisel verilere yazılmadı; merkezi yayın yapılmadı.
