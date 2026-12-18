# 5 - Güvenlik Kamerası

Hareket algılayan ve kişi görünce alarm veren basit bir güvenlik kamerası.

## Ne yapar?
1. MOG2 arka plan çıkarma ve morfolojik açma (`MORPH_OPEN`) ile hareket maskesi üretir.
2. Büyük konturların toplam alanı `MIN_ALAN` değerini geçerse MobileNetSSD çalışır. Hareket yokken model çalışmaz.
3. Skoru `ESIK` değerinden büyük bir **person** bulunursa:
   - Kişinin etrafına kutu ve skor yazar, üstte kırmızı **"ALARM: Kisi var"** bandı gösterir.
   - En az 3 saniyede bir proje klasörüne `olay_1.jpg`, `olay_2.jpg` ... fotoğrafı kaydeder.
   - `olay_kaydi.txt` dosyasına kare numarası ve kişi sayısını yazar.
   - Alarm başlayınca `kayit_1.mp4`, `kayit_2.mp4` ... videosunu kaydetmeye başlar. Kişi 3 saniye görünmezse kayıt kapanır.
4. Kişi yoksa "Hareket var" ya da "Sakin" yazar. Model çalıştığında altta FPS gösterilir.
5. Program kapanınca işlenen kare, hareketli kare, kişi görülen kare, fotoğraf ve video sayısını yazdırır.

## Ayarlar
Ayarlar dosyanın başında değiştirilir:

| Ayar | Varsayılan | Açıklama |
|------|------------|----------|
| `KAYNAK` | `"../../videos/walking2.mp4"` | Video yolu. Webcam için `0` yaz. |
| `MIN_ALAN` | `800` | Hareket sayılması için toplam kontur alanı (piksel) |
| `ESIK` | `0.5` | Kişi tespiti için en düşük güven skoru |

Model dosyaları kopyalanmaz. Script `501/Siniflandirma-Nesne_Tanima-Gercek_Zamanli_Nesne_Tanima/` klasöründeki `MobileNetSSD_deploy.prototxt` ve `.caffemodel` dosyalarını göreli yolla kullanır. Bu yüzden script kendi klasöründen çalıştırılmalıdır.

## Çalıştırma
```bash
cd projeler/5-Guvenlik_Kamerasi
python guvenlik_kamerasi.py
```
`mask` ve `guvenlik-kamerasi` pencereleri açılır. Çıkmak için `ESC` tuşuna bas.

## Kullanılan dersler
- `301/16-Arkaplan_Cikarma.py`: `createBackgroundSubtractorMOG2`
- `301/17-Hareketli_Nesnelerden_Arkaplan_Cikarma.py`: `morphologyEx`, `findContours`, `contourArea`
- `501/.../DNN_SSD_Gercek_Zamanli_Nesne_Tanima.py`: `readNetFromCaffe`, `blobFromImage`, SSD çıktısını okuma
- `501/Yuz_Algilama/DNN_Yuz_Tanima.py`: `getPerfProfile` ile FPS
- `201/10` ve `201/14`: `VideoCapture`, `CAP_PROP_FPS`, `VideoWriter`, `VideoWriter_fourcc`
