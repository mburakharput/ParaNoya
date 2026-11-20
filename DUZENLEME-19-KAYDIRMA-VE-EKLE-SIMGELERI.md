# Düzenleme 19 — Uygulama genelinde kaydırma ve artı simgeleri

- `ailefinans.py` genel Qt stiline dikey ve yatay `QScrollBar` kuralları eklendi.
- Liste, tablo, açılır liste ve içerik kaydırma alanlarında aynı ince (9 px) kaydırma tutamacı kullanılır. Açık ve koyu tema için renkler ayrıdır; fare üzerine gelince vurgu rengi değişir. Ok düğmeleri kaldırılmıştır.
- Eski, sadece belirli QScrollArea alanlarına uygulanan kaydırma stili kaldırıldı; sol menü tutamacı ayrı koyu renkli varyantını korur.
- `＋`/`+` ile başlayan düğmelerin artı simgesi `assets/ui_icons/plus.svg` dosyasından üretilir, metnin başındaki font karakterine güvenilmez.
- Turkuaz `accountPrimaryAction` ve `compactRecurringSave` düğmelerindeki simge rengi beyaza çevrilerek arka planda kaybolması önlendi.
- Açık/koyu tema geçişlerinde ikonlar yeniden renklendirilir.
- Düğme tıklama bağları ve finans verilerine ilişkin kod değiştirilmedi.

## Doğrulama

- `python -m unittest -q test_ui_scrollbar_plus_round19`: 4 test başarılı.
- Python sözdizimi kontrolü başarılı.
- Gerçek Windows/PySide6 görsel testi yapılmadı (çalışma ortamında PySide6 bulunmuyor).
