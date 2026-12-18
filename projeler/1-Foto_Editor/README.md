# 1 - Foto Editör

Klavyeyle kontrol edilen fotoğraf düzenleyici. Solda orijinal, sağda düzenlenmiş resim yan yana gösterilir. Resim 800 pikselden genişse küçültülür. Geçerli ayarlar sonuç resminin üstüne yazılır.

## Çalıştırma

Scripti kendi klasöründen çalıştır (PyCharm böyle çalıştırır):

```bash
cd projeler/1-Foto_Editor
python foto_editor.py
```

Resim yolu ve en fazla genişlik dosyanın başındaki `RESIM` ve `MAKS_GENISLIK` değişkenlerinden değiştirilir.

## Tuşlar

| Tuş | Etki |
|---|---|
| `1`-`6` | Mod: normal, gri, histogram eşitleme, Canny, Sobel, karakalem |
| `w` / `s` | Parlaklık +10 / -10 |
| `e` / `d` | Kontrast +0.1 / -0.1 |
| `b` | Gauss bulanıklık seviyesi (0-3 arası döner) |
| `k` | Keskinleştirme aç/kapat |
| `f` | Bilateral filtre aç/kapat |
| `h` | Sonucun B/G/R histogramını matplotlib ile gösterir |
| `r` | Ayarları sıfırlar |
| `c` | Sonucu `kayit_1.jpg`, `kayit_2.jpg`... olarak proje klasörüne kaydeder |
| `ESC` | Çıkış |

## Kullanılan dersler

- `201/1-Aritmetik_Islemler.py`: karakalem için `cv.divide`
- `301/1-Renk_Uzayi_Degistirme.py`: gri dönüşüm
- `301/4-Histogram_Olusturma.py`: `cv.calcHist` ve `plt.plot`
- `301/5-Histogram_Esitleme.py`: `cv.equalizeHist`
- `301/7-Kenarlari_Koruyan_Filtreleme.py`, `301/8-Gauss_Duzlestirme_Filtresi.py`: bilateral ve Gauss filtre
- `301/9-Sobel_Filtresi.py`: x/y gradyanları
- `301/10-Canny_Kenar_Tespiti.py`: Canny kenar tespiti
- `401/2-Goruntuyu_Keskinlestirme.py`: `filter2D` ile keskinleştirme
