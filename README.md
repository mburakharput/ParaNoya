<p align="center">
  <img src="assets/paranoya_mascot.png" alt="ParaNoya Logo" width="96" height="96" />
</p>

<h1 align="center">ParaNoya</h1>

<p align="center">
  <strong>Paranın peşini bırakma! — Bireysel ve aile finansı, banka hesapları, kredi kartları, taksitler ve akıllı belge yönetimi için yerel Windows uygulaması.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white" alt="Python 3" />
  <img src="https://img.shields.io/badge/PySide6-Qt6-41CD52?logo=qt&logoColor=white" alt="PySide6" />
  <img src="https://img.shields.io/badge/Storage-Local%20First-003B57" alt="Local First" />
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?logo=windows&logoColor=white" alt="Windows" />
  <img src="https://img.shields.io/badge/License-MIT-indigo" alt="MIT License" />
</p>

---

## Öne Çıkan Özellikler

- **Bireysel & Aile Profilleri:** Banka ve nakit hesapları, gelir-gider takibi, hesaplar arası transferler, bakiye özetleri ve detaylı finansal raporlar.
- **Kredi Kartı & KMH Yönetimi:** Alışveriş taksitleri, dönem borcu/ödeme takibi, KMH ve taksitli KMH kayıtları.
- **Düzenli Faturalar & Abonelikler:** Tekrarlanan dönemlerin tekil ödeme kaydı ve yaklaşan ödeme takibi.
- **Akıllı Belge Merkezi (`document_center.py`):** PDF, Excel, CSV ve TXT ekstre/belge önizlemesi ve onaylı işlem aktarımı.
- **Ürün, Garanti & Servis Takibi:** Satın alınan ürünlerin garanti süreleri, faturaları ve servis geçmişi.
- **Güvenli Yedekleme & Modern Arayüz:** Tek tıkla yedekleme/geri yükleme, açık/koyu tema, Türkçe banka logoları (`bank_logo_manager.py`) ve uygulama içi güncelleme.

---

## Kurulum & Çalıştırma

```powershell
git clone https://github.com/mburakharput/ParaNoya.git
cd ParaNoya
py -3 -m pip install -r .\requirements.txt
.\Baslat.bat
```
*(Not: `Baslat.bat` geliştirme önizlemesini yalıtılmış bir deneme veri klasöründe açar; kurulu uygulamanın kişisel veritabanına dokunmaz. Ana giriş dosyası `ailefinans.py` olarak korunmuştur.)*

### Testleri Çalıştırma
```powershell
powershell -ExecutionPolicy Bypass -File .\release_tools\Test-ParaNoya-Local.ps1
```

---

## Proje Yapısı

```text
ParaNoya/
├── ailefinans.py           # Ana uygulama giriş noktası
├── document_center.py      # Akıllı Belge Merkezi (PDF/Excel/CSV/TXT)
├── document_intake.py      # Belge ayrıştırma ve aktarım motoru
├── card_catalog.py         # Banka ve kredi kartı kataloğu
├── bank_logo_manager.py    # Banka logo yönetimi ve önbelleği
├── backup_manager.py       # Güvenli yedekleme ve geri yükleme
├── central_updates.py      # Merkezî sürüm ve güncelleme kontrolü
├── assets/                 # Uygulama simgeleri ve görsel varlıklar
├── build-windows.ps1       # Windows derleme betiği
└── Baslat.bat              # Hızlı geliştirme başlatıcısı
```

---

## İndirme

Yayınlanmış Windows kurulum paketleri [Software Releases](https://github.com/mburakharput/Software-Releases) deposunda sunulmaktadır.

---

## Lisans

Bu proje [MIT Lisansı](LICENSE) altında lisanslanmıştır.
