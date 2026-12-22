<p align="center">
  <img src="assets/paranoya_mascot.png" alt="ParaNoya Logo" width="96" height="96" />
</p>

<h1 align="center">ParaNoya</h1>

<p align="center">
  <strong>Windows için kişisel ve aile finansı, bütçe, banka hesapları ve belge yönetimi uygulaması.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/PySide6-41CD52?logo=qt&logoColor=white" alt="PySide6" />
  <img src="https://img.shields.io/badge/Windows-0078D4" alt="Windows" />
  <img src="https://img.shields.io/badge/SQLite-003B57?logo=sqlite" alt="SQLite" />
  <img src="https://img.shields.io/badge/Security-Ed25519%20%2B%20SHA256-16A34A" alt="Ed25519 and SHA-256" />
  <img src="https://img.shields.io/badge/License-MIT-indigo" alt="MIT License" />
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/Dil-Türkçe-E30A17?style=for-the-badge" alt="Türkçe" /></a>
  <a href="README.en.md"><img src="https://img.shields.io/badge/Language-English-2563EB?style=for-the-badge" alt="English" /></a>
</p>

---

**Kaynak sürüm:** `1.2.5.8` (`release-config.json`)  
**Platform:** Windows, Python 3, PySide6  
**Uygulama adı:** ParaNoya — Paranın peşini bırakma!  
**Kaynak depo:** https://github.com/mburakharput/ParaNoya  
**Merkezî yayın deposu:** https://github.com/mburakharput/uygulama-guncellemeleri

Bu belge, eski geliştirme sürümü açıklamalarının ve güncel çalışma talimatlarının
tekleştirilmiş karşılığıdır. Önceki sürümlerin ayrıntılı değişiklikleri GitHub
geçmişinde; mevcut sürüm özeti `RELEASE-NOTES.md` dosyasındadır.

---

## Öne Çıkan Özellikler

- Bireysel ve aile profilleri; banka/nakit hesapları, gelir-gider, transfer, bakiye ve raporlar.
- Kredi kartları, alışveriş taksitleri, kart ödemeleri, KMH ve taksitli KMH.
- Düzenli faturalar ve abonelikler; tekrarlanan dönemlerin tekil ödeme kaydı.
- Aile üyeleri, ortak gider paylaşımı ve geçmiş kayıt düzeltmeleri.
- Ürün/garanti, servis ve ürün belgeleri.
- Akıllı Belge Merkezi: PDF, Excel, CSV, TXT önizleme ve onaylı aktarım işlemleri.
- Güvenli yedekleme/geri yükleme, bağlı kayıt koruması ve uygulama içi güncelleme.
- Açık/koyu tema, banka görselleri ve küçük pencerede kaydırılabilir ekranlar.

---

## Kurulum & Çalıştırma

Windows PowerShell'de proje kökünden:

```powershell
py -3 -m pip install -r .\requirements.txt
.\Baslat.bat
```

`Baslat.bat` geliştirme önizlemesini ayrı bir deneme veri klasöründe başlatır;
kurulu uygulamanın kişisel veritabanını kullanmaz. Ana kaynak girişi geçmişle
uyumluluk için **`ailefinans.py`** adını korur; sırf yeniden adlandırma amacıyla
değiştirilmez.

---

## Testler

```powershell
powershell -ExecutionPolicy Bypass -File .\release_tools\Test-ParaNoya-Local.ps1
```

Betik test verisini geçici klasörde oluşturup siler. Bu paketteki testler
katalog, banka görselleri, arayüz, finans, yedek, belge, güncelleyici ve güvenlik
kontrollerini kapsar. Bu düzenlemede 219 test denemesi: 201 başarılı, 2 atlanan, 16 bağımlılık nedeniyle yüklenemeyen modül.
Windows üzerinde tam test çalıştırılmalıdır.

---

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

---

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

---

## Veri koruma

- Geçmiş sürümlerle uyumlu kişisel veri yolu: `%USERPROFILE%\AileFinans`.
- Kullanıcı veritabanını, belge eklerini, kurulu uygulamayı veya yedeklerini kaynak
  kod temizliği amacıyla **silme ya da üzerine yazma**.
- Geliştirme, test ve sağlık kontrolleri ayrı veri klasörü kullanmalıdır.
- Finansal kayıtlar uçtan uca şifreli kişisel kasa olarak değerlendirilmemelidir;
  belge ayrıştırma ve banka takvimlerinde otomatik çıkarımları doğrulayın.

---

## Proje Yapısı

```text
ParaNoya/
├── ailefinans.py             # Ana uygulama giriş noktası
├── src/
│   ├── core/
│   ├── finance/
│   ├── banking/
│   ├── documents/
│   ├── storage/
│   ├── updates/
│   ├── ui/
│   └── utils/
├── tests/                    # Kategorilere ayrılmış regresyon testleri
├── assets/
├── scripts/
├── docs/
├── installer/
├── release_tools/
├── .github/workflows/
├── Baslat.bat
├── build-windows.ps1
├── ParaNoya.spec
├── requirements.txt
├── requirements-build.txt
├── release-config.json
├── windows-build.json
├── README.md
├── README.en.md
└── LICENSE
```

Yerel yardımcılar: `python -m scripts.yedekle` (yalnız bilinçli yedekleme isteğinde), `python -m unittest discover -v`. Ayrıntılı taşıma listesi `docs/moves.json` ve denetim raporu `docs/MIMARI-RAPOR.md` içindedir.

---

## Belge Merkezi — OCR ve toplu belge alma (geliştirme)

Belge Merkezi'nde çoklu dosya/klasör seçimi, yerel dosya sürükle-bırak, XML UBL faturaları, taranmış PDF/görsel için **isteğe bağlı yerel OCR** ve kullanıcının onayına bağlı kayıt eşleştirmesi bulunur. OCR seçilmedikçe tarama başlatılmaz; finans kayıtları otomatik olarak oluşturulmaz. En fazla 500 dosya aynı toplu işte seçilebilir; alt klasörler taranmaz.

OCR için Python ortamında `Pillow` gerekir (`requirements.txt` içerir). Windows'ta ayrıca **Tesseract OCR** ve Türkçe/İngilizce `tur` ve `eng` dil dosyaları gereklidir. Tesseract cihazda PATH üzerinden bulunabilir. Çevrimdışı, kullanıcı tarafından sağlanmış bir kopya istenirse **yerel derleme öncesi** `packaging/ocr-runtime/tesseract.exe`, `packaging/ocr-runtime/tessdata/tur.traineddata` ve `packaging/ocr-runtime/tessdata/eng.traineddata` dosyaları hazırlanmalıdır. Derleme betiği bu dosyaları kontrol edip uygulama çıktı klasörüne kopyalar; uygulama o konumdan kullanır. ParaNoya bu bileşenleri internetten indirmez veya bu kaynak ZIP'e eklemez. Dağıtım öncesinde Tesseract ve bağımlılıklarının lisans koşullarını gözden geçirin.

PDF'lerde ilk 25 sayfa değerlendirilir; metin katmanı yeterli sayfalar yeniden OCR'den geçirilmez. OCR'nin sayfa başına zaman ve piksel sınırları vardır. 25 sayfadan uzun belgeler **tam okunmuş sayılmamalıdır**; gerekiyorsa ayrı PDF parçaları hâlinde inceleyin. Eksik OCR sonucu, doğrulanmış fatura veya ödeme kanıtı değildir.

**Durum:** Belge Merkezi geliştirme kaynağıdır. Gerçek Windows GUI, OCR ve kurulum kabul testleri ertelendi. Kullanıcının yüklü uygulaması ve kişisel veri klasörü değiştirilmez.

---

## İndirme

Windows yayınları için [merkezî yayın deposunu](https://github.com/mburakharput/uygulama-guncellemeleri) ziyaret edin.

---

## Lisans

Bu proje [MIT Lisansı](LICENSE) altında lisanslanmıştır. Üçüncü taraf bileşenler kendi lisans koşullarına tabidir.
