# 8 - Yüz Anonimleştirici

Webcam, video ya da resimdeki yüzleri DNN modeli (Caffe SSD, `res10_300x300`) ile bulur. Sadece yüz bölgesini (ROI) gizler: bulanıklaştırır, pikselleştirir ya da siyaha boyar. Ekranda yüz sayısı, FPS ve mod yazar.

Model dosyaları `501/Yuz_Algilama/` klasöründen okunur (`deploy.prototxt.txt`, `res10_300x300_ssd_iter_140000.caffemodel`). Betik kendi klasöründen çalıştırılmalı (PyCharm böyle çalıştırır).

## Ayarlar

Ayarlar dosyanın başındaki değişkenlerden değiştirilir:

| Ayar | Açıklama |
|---|---|
| `KAYNAK` | `0` webcam, `"../../videos/man_speak.mp4"` gibi video yolu ya da `"../../images/kadin.jpg"` gibi resim yolu |
| `MOD` | `1` bulanık, `2` piksel, `3` siyah |
| `ESIK` | Güven eşiği, varsayılan `0.5` |
| `KAYDET` | `True` ise resimde `anonim.jpg`, video/webcam'de `anonim.mp4` kaydedilir |

Resim kaynağında sonuç bir kez gösterilir, herhangi bir tuşla kapanır.

## Tuşlar (video / webcam)

| Tuş | İşlev |
|---|---|
| `1` / `2` / `3` | Modu değiştir: bulanık / piksel / siyah |
| `c` | Anlık görüntüyü `kayit_1.jpg`, `kayit_2.jpg` ... olarak kaydet |
| `ESC` | Çıkış |

## Kullanılan dersler

- `501/Yuz_Algilama/DNN_Yuz_Tanima.py`: `readNetFromCaffe`, `blobFromImage`, güven skoru, `getPerfProfile` ile FPS
- `301/3-Ilgilenlen_Alan.py`: ROI kesme ve geri yapıştırma, `cv.resize` (piksel modu: 8x8'e küçült, sonra eski boyuta büyüt)
- `301/8-Gauss_Duzlestirme_Filtresi.py`: `cv.GaussianBlur`, çekirdek boyutu yüz genişliğine göre
- `201/14-Video_Okuma_Yazma_2.py` ve `201/10-Video_Okuma_Yazma.py`: video döngüsü, tuşla mod değiştirme, `VideoWriter`

Not: Model insan yüzü için eğitildi, ama `0.5` eşiğinde bazı köpek yüzlerini de yüz sayabilir. Gerekirse `ESIK` değerini yükseltin.
