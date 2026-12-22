# ParaNoya 1.2.5.8 — Mimari düzenleme raporu

Temel: 21. paket. Ana giriş ailefinans.py parçalanmadı. Eski yapı: 117 kök dosya, düz Python modülleri ve testler; assets, installer, release_tools ve .github ayrıydı. Yeni yapı: 12 kök dosya (İngilizce README dahil), src altında görev paketleri, tests altında görev paketleri, scripts ve docs. Taşıma envanteri moves.json dosyasında (106 dosya). Hiçbir orijinal dosya silinmedi; eski notlar arşivlendi. Kullanılmayan dosyalar kesin olarak doğrulanamadığından tutuldu.

## Bağımlılıklar
Mutlak src paket importları, testler arası importlar, mock hedefleri, SVG ve OCR kaynak kökleri, manifest yolu, smoke alt süreç yolu, SPEC updater giriş ve hidden importları güncellendi. PowerShell kök kontrolü ve kritik test modülleri, CI ikon kontrol komutu ve kurulum kontrol importu güncellendi. Release araçları, RELEASE-NOTES.md, yapılandırmalar, giriş, BAT, SPEC ve derleme betiği kökte/özgün konumunda korundu. scripts yardımcıları kökten python -m scripts.yedekle ve python -m scripts.verify_windows_icons olarak çağrılır. İmza algoritması, anahtar, SHA-256, veri yolu ve finans mantığı değiştirilmedi.

## Testler
Önce: 219 deneme, 200 başarılı, 1 başarısız, 16 yükleme hatası, 2 atlama. Tarihe bağımlı rapor testi aile giderini bugünün tarihine kaydedip Kasım 2026 bekliyordu; test verisi sabit tarihe alındı, beklenti korunuyor. Sonra: 219 deneme, 201 başarılı, 16 yükleme hatası, 2 atlama, çalışan testlerde başarısızlık yok. 5 PySide6 ve 11 nacl yükleme hatası. Paket yükleme denemesi başarısız. 114 Python dosyası AST kontrolünden geçti. Eski yerel modül importları AST ile tarandı; kalmadı. Test günlükleri ektedir. Testler silinmedi veya yeni atlama eklenmedi.

## Derleme ve PackPilot
Smoke denemesi PySide6 eksikliğiyle, PyInstaller denemesi modül eksikliğiyle durdu. Windows/PowerShell, gerçek GUI, kurulum, imzalı güncelleme, OCR ve PackPilot uçtan uca doğrulanmadı. PackPilot kök girişleri ve yapılandırmaları korundu; bu yalnız statik uyumluluk önlemidir. GitHub'a yazılmadı. GitHub güncel dal/PR/CI/yayın kontrolü bu çalışmada tamamlanmadı. Kurulu uygulamaya veya kişisel veriye yazılmadı.
