# 5 - Güvenlik Kamerası

Hareket algılayan ve kişi görünce alarm veren basit bir güvenlik kamerası.

## Ne yapar?
1. **MOG2 arka plan çıkarma** ve morfolojik açma/kapama ile hareket maskesi üretir.
2. Toplam hareket alanı `--min-alan` değerini geçerse, CPU tasarrufu için **yalnızca o zaman** MobileNetSSD çalışır.
3. Skoru 0.5'ten büyük bir **person** bulunursa:
   - Kişinin etrafına kutu çizer ve kırmızı **"ALARM: Kisi tespit edildi"** bandını gösterir.
   - En fazla 3 saniyede bir `cikti/olaylar/` klasörüne zaman damgalı fotoğraf kaydeder.
   - `cikti/olay_kaydi.csv` dosyasına bir satır ekler (`zaman, kisi_sayisi, skor`).
   - Alarm sürdüğü sürece ve bittikten sonraki 3 saniye boyunca `cikti/kayitlar/` klasörüne mp4v klip kaydeder.
4. Kişi yoksa durum bandında "Hareket var" ya da "Sakin" yazar. Görüntünün altında tarih-saat ve FPS gösterilir.

## Çalıştırma
```bash
# Webcam ile
python guvenlik_kamerasi.py
# Video dosyasıyla
python guvenlik_kamerasi.py --kaynak ../../videos/walking2.mp4 --min-alan 800
# Görüntü penceresi açmadan test (walking2.mp4, ~200 kare)
python guvenlik_kamerasi.py --test
```
Model dosyaları kopyalanmaz. Script, `501/Siniflandirma-Nesne_Tanima-Gercek_Zamanli_Nesne_Tanima/` klasöründeki `MobileNetSSD_deploy.prototxt` ve `.caffemodel` dosyalarını kendi konumuna göre bulur.

## Tuşlar
| Tuş | İşlev |
|-----|-------|
| `m` | Maske penceresini aç/kapat |
| `p` | Duraklat / devam et |
| `ESC` | Çıkış |

## Kullanılan dersler ve teknikler
- `301/16-Arkaplan_Cikarma.py`: `createBackgroundSubtractorMOG2`
- `301/17-Hareketli_Nesnelerden_Arkaplan_Cikarma.py`: morfoloji, `findContours`, `contourArea`
- `501/.../DNN_SSD_Gercek_Zamanli_Nesne_Tanima.py`: `readNetFromCaffe`, `blobFromImage`, SSD çıktısını okuma
- `201/14-Video_Okuma_Yazma_2.py`: `VideoCapture`, kare kare işleme; kayıt için `VideoWriter`
- `201/12-Geometrik_Sekiller_Cizme.py`: `rectangle` ve `putText` ile kutu, bant ve yazılar
