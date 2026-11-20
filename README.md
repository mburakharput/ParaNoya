# ParaNoya — Windows finans yönetimi

**Kaynak sürüm:** `1.2.5.8` (`release-config.json`)  
**Platform:** Windows, Python 3, PySide6  
**Uygulama adı:** ParaNoya — Paranın peşini bırakma!  
**Kaynak depo:** https://github.com/mburakharput/ParaNoya  
**Merkezî yayın deposu:** https://github.com/mburakharput/uygulama-guncellemeleri

Bu belge, eski geliştirme sürümü açıklamalarının ve güncel çalışma talimatlarının
tekleştirilmiş karşılığıdır. Önceki sürümlerin ayrıntılı değişiklikleri GitHub
geçmişinde; mevcut sürüm özeti `RELEASE-NOTES.md` dosyasındadır.

## İşlevler

- Bireysel ve aile profilleri; banka/nakit hesapları, gelir-gider, transfer, bakiye ve raporlar.
- Kredi kartları, alışveriş taksitleri, kart ödemeleri, KMH ve taksitli KMH.
- Düzenli faturalar ve abonelikler; tekrarlanan dönemlerin tekil ödeme kaydı.
- Aile üyeleri, ortak gider paylaşımı ve geçmiş kayıt düzeltmeleri.
- Ürün/garanti, servis ve ürün belgeleri.
- Akıllı Belge Merkezi: PDF, Excel, CSV, TXT önizleme ve onaylı aktarım işlemleri.
- Güvenli yedekleme/geri yükleme, bağlı kayıt koruması ve uygulama içi güncelleme.
- Açık/koyu tema, banka görselleri ve küçük pencerede kaydırılabilir ekranlar.

## Kaynak kodu çalıştırma

Windows PowerShell'de proje kökünden:

```powershell
py -3 -m pip install -r .\requirements.txt
.\Baslat.bat
```

`Baslat.bat` geliştirme önizlemesini ayrı bir deneme veri klasöründe başlatır;
kurulu uygulamanın kişisel veritabanını kullanmaz. Ana kaynak girişi geçmişle
uyumluluk için **`ailefinans.py`** adını korur; sırf yeniden adlandırma amacıyla
değiştirilmez.

## Testler

```powershell
powershell -ExecutionPolicy Bypass -File .\release_tools\Test-ParaNoya-Local.ps1
```

Betik test verisini geçici klasörde oluşturup siler. Bu paketteki testler
katalog, banka görselleri, arayüz, finans, yedek, belge, güncelleyici ve güvenlik
kontrollerini kapsar. **Son kullanıcı tarafından bildirilen sonuç: 237 test geçti.**
Temizlik sonrası otomatik testler yeniden çalıştırılmalıdır; yalnızca testlerin
dosyalar arası gruplaması değiştirildi, test yöntemleri silinmedi.

## Windows uygulaması derleme

```powershell
.\build-windows.ps1 -Version 1.2.5.8
```

Betik verilen sürümü doğrular; bağımlılıkları hazırlar, yerel testleri ve
sağlık kontrollerini çalıştırır, `ParaNoya.exe` ile `ParaNoyaUpdater.exe` ve
bağımlılıklarını `dist\` altında üretir. Ana EXE `windows-build.json` içindeki
`executable` alanıyla tanımlanır. Betik **Inno Setup çalıştırmaz, Setup EXE
oluşturmaz**. İleride başka sürüm verilecekse sürüm uygulama, EXE metadata ve
güncelleme yapılandırmasında derleme sırasında eşleştirilir.

## Güncelleme ve yayın güvenliği

Güncellemeler yalnız `mburakharput/uygulama-guncellemeleri` deposundaki
`ParaNoya-v<SÜRÜM>` etiketinden değerlendirilir. Yayın manifesti
`ParaNoya-<SÜRÜM>-manifest.json` ve imzası `.sig` adıyla bulunur.
Mevcut güvenilir Ed25519 **açık** anahtarı ile imza doğrulanır; uygulama kimliği,
sürüm, etiket, güvenli **EXE dosya adı**, dosya boyutu ve SHA-256 özeti
karşılaştırılır. Setup dosyası, yalnız doğrulanmış manifestteki `name` alanının
birebir karşılığıysa kabul edilir. Eski sürümden dosya adı türetilmez.

Güncelleme için mevcut kurulumun kaydı ve kapsamı doğrulanır. Kurulumdan önce
veri bütünlüğü ve yedek koşulları korunur; UAC ve açık kullanıcı onayı gereken
aşamalarda otomatik onay verilmez. Özel imza anahtarı yalnız yayıncının
bilgisayarında bulunmalıdır; GitHub'a veya bu kaynak paketine konulmaz.

Mevcut kurulum tarifleri `installer/ParaNoya.iss` ve `release_tools/` içindedir.
Bunlar yalnız uygulama derlemesi için çalıştırılmaz. Yayınlama ayrı onay gerektirir.

## Veri koruma

- Geçmiş sürümlerle uyumlu kişisel veri yolu: `%USERPROFILE%\AileFinans`.
- Kullanıcı veritabanını, belge eklerini, kurulu uygulamayı veya yedeklerini kaynak
  kod temizliği amacıyla **silme ya da üzerine yazma**.
- Geliştirme, test ve sağlık kontrolleri ayrı veri klasörü kullanmalıdır.
- Finansal kayıtlar uçtan uca şifreli kişisel kasa olarak değerlendirilmemelidir;
  belge ayrıştırma ve banka takvimlerinde otomatik çıkarımları doğrulayın.

## Kaynak klasörü düzeni

| Konum | Görev |
|---|---|
| `ailefinans.py` | Masaüstü arayüz ve başlangıç |
| `finance_core.py`, `v04_core.py`, `kmh_core.py` | Finans, kart ve KMH çekirdeği |
| `recurring_core.py`, `product_core.py`, `document_center.py` | Düzenli işlemler, ürünler, belgeler |
| `backup_manager.py`, `record_manager.py` | Yedek ve kayıt bütünlüğü |
| `central_updates.py`, `signed_release.py`, `verified_download.py` | Güvenilir güncelleme keşfi ve indirme |
| `update_agent.py`, `update_*`, `installed_app.py` | Kurulum geçişi ve güncelleme yardımcıları |
| `test_*.py` | Yerel regresyon ve güvenlik testleri |
| `assets/`, `installer/`, `release_tools/` | Görseller, kurulum tarifi ve yayın yardımcıları |
| `ParaNoya.spec`, `build-windows.ps1`, `windows-build.json` | Windows EXE derlemesi |

Banka marka varlıklarına ilişkin kaynak ve kullanım bilgileri
`assets/banks/README.md` içindedir.

## Kaynak temizliği

- Eski `DENETIM-2026-10-29.md` kaldırıldı: eski `main` SHA'sı, eski PR/dal durumu ve
  eski ZIP bulguları güncel teknik durum için güvenilir değildi.
- `test_v051.py` testleri `test_catalog.py` içine; `test_logo_autoupdate.py`
  testleri `test_bank_logos.py` içine; `test_bank_selector_source.py` testleri
  `test_bank_visuals.py` içine aktarıldı.
- **Test yöntemi silinmedi.** Kapsam ve üretim kaynak kodu korundu; yalnız
  dokümantasyon ve test dosyası organizasyonu düzenlendi.
- `RELEASE-NOTES.md` korundu: yayın betikleri bu dosyayı kullanıyor.


## Belge Merkezi — OCR ve toplu belge alma (geliştirme)

Belge Merkezi'nde çoklu dosya/klasör seçimi, yerel dosya sürükle-bırak, XML UBL faturaları, taranmış PDF/görsel için **isteğe bağlı yerel OCR** ve kullanıcının onayına bağlı kayıt eşleştirmesi bulunur. OCR seçilmedikçe tarama başlatılmaz; finans kayıtları otomatik olarak oluşturulmaz. En fazla 500 dosya aynı toplu işte seçilebilir; alt klasörler taranmaz.

OCR için Python ortamında `Pillow` gerekir (`requirements.txt` içerir). Windows'ta ayrıca **Tesseract OCR** ve Türkçe/İngilizce `tur` ve `eng` dil dosyaları gereklidir. Tesseract cihazda PATH üzerinden bulunabilir. Çevrimdışı, kullanıcı tarafından sağlanmış bir kopya istenirse **yerel derleme öncesi** `packaging/ocr-runtime/tesseract.exe`, `packaging/ocr-runtime/tessdata/tur.traineddata` ve `packaging/ocr-runtime/tessdata/eng.traineddata` dosyaları hazırlanmalıdır. Derleme betiği bu dosyaları kontrol edip uygulama çıktı klasörüne kopyalar; uygulama o konumdan kullanır. ParaNoya bu bileşenleri internetten indirmez veya bu kaynak ZIP'e eklemez. Dağıtım öncesinde Tesseract ve bağımlılıklarının lisans koşullarını gözden geçirin.

PDF'lerde ilk 25 sayfa değerlendirilir; metin katmanı yeterli sayfalar yeniden OCR'den geçirilmez. OCR'nin sayfa başına zaman ve piksel sınırları vardır. 25 sayfadan uzun belgeler **tam okunmuş sayılmamalıdır**; gerekiyorsa ayrı PDF parçaları hâlinde inceleyin. Eksik OCR sonucu, doğrulanmış fatura veya ödeme kanıtı değildir.

**Durum:** Belge Merkezi geliştirme kaynağıdır. Gerçek Windows GUI, OCR ve kurulum kabul testleri ertelendi. Kullanıcının yüklü uygulaması ve kişisel veri klasörü değiştirilmez.
