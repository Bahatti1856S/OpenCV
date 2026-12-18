# 1 - Foto Editör

Trackbar ile kontrol edilen canlı fotoğraf düzenleyici. Solda orijinal, sağda düzenlenmiş görüntü yan yana gösterilir (büyük resimler ~1280 px genişliğe küçültülür).

## Çalıştırma

```bash
# Repo kökünden ya da proje klasöründen çalışır
python projeler/1-Foto_Editor/foto_editor.py                  # varsayılan: images/manzara.jpg
python projeler/1-Foto_Editor/foto_editor.py ../../images/surat.jpg
python projeler/1-Foto_Editor/foto_editor.py --test           # pencere açmadan tüm modları dener
```

`--test` her modu sıfırdan farklı ayarlarla çalıştırır, sonuçları `cikti/test_modN.jpg` olarak yazar ve `OK` basar.

## Trackbarlar

| Trackbar | Etki |
|---|---|
| Parlaklik | 100 = değişiklik yok, altı karartır, üstü aydınlatır |
| Kontrast | 100 = 1.0 kat |
| Gauss | Gauss bulanıklık (çekirdek = 2n+1) |
| Keskinlik | Keskinleştirme gücü (5 = dersteki çekirdek) |
| Bilateral | Kenarları koruyan yumuşatma |
| Mod | 0 normal, 1 gri, 2 histogram eşitleme (YCrCb Y kanalı), 3 Canny, 4 Sobel, 5 karakalem |

## Tuşlar

- `s`: sonucu tam çözünürlükte `cikti/` klasörüne zaman damgalı kaydeder
- `h`: sonucun B/G/R histogramını gösterir
- `r`: trackbarları sıfırlar
- `ESC`: çıkış

## Kullanılan dersler / teknikler

- `201/1-Aritmetik_Islemler.py`: parlaklık/kontrast, karakalem için `cv.divide`
- `201/8-Piksel_Normalizasyonu.py`: Sobel çıktısında `NORM_MINMAX`
- `301/1-Renk_Uzayi_Degistirme.py`: gri ve YCrCb dönüşümleri
- `301/4-Histogram_Olusturma.py`: `cv.calcHist` ile histogram
- `301/5-Histogram_Esitleme.py`: `cv.equalizeHist`
- `301/7-Kenarlari_Koruyan_Filtreleme.py`, `301/8-Gauss_Duzlestirme_Filtresi.py`: bilateral ve Gauss filtre
- `301/9-Sobel_Filtresi.py`: x/y gradyanları
- `301/10-Canny_Kenar_Tespiti.py`: Canny kenar tespiti
- `401/2-Goruntuyu_Keskinlestirme.py`: `filter2D` ile keskinleştirme çekirdeği

İşleme hattı `uygula(img, ayarlar)` saf fonksiyonundadır; GUI olmadan test edilebilir.
