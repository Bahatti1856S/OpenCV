# 8 - Yüz Anonimleştirici

Webcam, resim ya da videodaki yüzleri DNN (Caffe SSD, `res10_300x300`) ile bulur. Yalnızca yüz bölgesini (ROI) anonimleştirir: bulanıklaştırır, pikselleştirir, siyaha boyar ya da emoji benzeri sarı bir elipsle kapatır. Ekranda yüz sayısı, FPS ve aktif mod yazar.

Model dosyaları kopyalanmaz. Betik `501/Yuz_Algilama/` klasöründeki `deploy.prototxt.txt` ve `res10_300x300_ssd_iter_140000.caffemodel` dosyalarını kendi konumuna göre bulur.

## Çalıştırma

```bash
# Webcam (varsayılan)
python yuz_anonimlestirici.py

# Resim, piksel modu, sonucu kaydet
python yuz_anonimlestirici.py --kaynak ../../images/kadin.jpg --mod piksel --kaydet sonuc.jpg

# Video, siyah mod, işlenmiş videoyu mp4v olarak kaydet
python yuz_anonimlestirici.py --kaynak ../../videos/man_speak.mp4 --mod siyah --kaydet cikti.mp4

# Pencere açmadan otomatik test (çıktılar cikti/ klasörüne)
python yuz_anonimlestirici.py --test
```

| Parametre | Açıklama |
|---|---|
| `--kaynak` | `0` webcam (varsayılan), resim yolu ya da video yolu |
| `--mod` | `bulanik` (varsayılan), `piksel`, `siyah`, `emoji` |
| `--esik` | Güven eşiği, varsayılan `0.5` |
| `--kaydet` | Çıktı dosyası: resimde işlenmiş resim, videoda işlenmiş video |
| `--test` | Pencere açmadan resimler ve `man_speak.mp4` üzerinde test eder |

## Tuşlar

| Tuş | İşlev |
|---|---|
| `1` / `2` / `3` / `4` | Modu değiştir: bulanik / piksel / siyah / emoji |
| `d` | Yüz kutularını ve skorları göster/gizle |
| `s` | Anlık görüntüyü `cikti/` klasörüne kaydet |
| `ESC` | Çıkış |

## Kullanılan dersler ve teknikler

- `501/Yuz_Algilama/DNN_Yuz_Tanima.py`: `readNetFromCaffe`, `blobFromImage`, güven skoru ile yüz tespiti
- `301/3-Ilgilenlen_Alan.py`: ROI kesme ve geri yapıştırma, `cv.resize` (pikselleştirme: küçült, sonra `INTER_NEAREST` ile büyüt)
- `301/8-Gauss_Duzlestirme_Filtresi.py`: `cv.GaussianBlur`; çekirdek boyutu yüz boyutuyla orantılı
- `201/14-Video_Okuma_Yazma_2.py`: `VideoCapture` döngüsü, tuşla mod değiştirme, `VideoWriter` (mp4v)

Not: Model insan yüzü için eğitilmiştir, ama `0.5` eşiğinde bazı köpek yüzlerini de yüz sayabilir. Eşiği yükseltmek için `--esik` kullanın.
