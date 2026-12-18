# 3 - QR Okuyucu

Webcam, resim veya video üzerinden QR kodları okuyan küçük bir OpenCV projesi.

## Ne yapar?
- `cv.QRCodeDetector` ile kareyi tarar. Önce `detectAndDecodeMulti` ile birden fazla kodu okumayı dener. Olmazsa tek kod için `detectAndDecode` kullanır.
- Her QR kodun etrafına çokgen çizer, çözülen metni kodun üstüne yazar. Okunamayan kod kırmızı, okunan kod yeşil çizilir.
- Veri `http://`, `https://` veya `www.` ile başlıyorsa `URL:` etiketi koyar.
- Canlı modda (webcam/video) FPS gösterir.
- Daha önce görülmemiş her veriyi konsola yazar ve `okunanlar.csv` dosyasına (`zaman, veri`) ekler. Aynı veri oturum içinde tekrar yazılmaz.

## Çalıştırma
```bash
# Repo kökünden ya da proje klasöründen çalışır (yollar script dosyasına göre çözülür)
python qr_okuyucu.py                               # webcam (varsayılan, --kaynak 0)
python qr_okuyucu.py --kaynak ../../images/qr.png  # resim: sonucu gösterir, tuş bekler
python qr_okuyucu.py --kaynak video.mp4            # video dosyası
python qr_okuyucu.py --test                        # pencere açmadan images/qr.png testi
```
`--test` modu `images/qr.png` resminde en az bir kodun çözüldüğünü doğrular. İşaretli resmi `cikti/` klasörüne, veriyi CSV'ye yazar ve sonunda `OK` basar.

## Tuşlar
| Tuş | İşlev |
|-----|-------|
| `s` | Anlık görüntüyü `cikti/` klasörüne kaydeder |
| `c` | Görülenler listesini temizler (aynı kod tekrar kaydedilir) |
| `ESC` | Çıkış (resim modunda `s` dışındaki her tuş çıkar) |

## Kullanılan dersler / teknikler
- `501/QR_Kodu_Algilama.py`: `QRCodeDetector`, `detectAndDecode`, gri tonlamaya çevirme.
- `201/10-Video_Okuma_Yazma.py`, `201/14-Video_Okuma_Yazma_2.py`: `VideoCapture`, kare okuma döngüsü, `waitKey` ile tuş kontrolü (ESC=27).
- `201/12-Geometrik_Sekiller_Cizme.py`: `polylines`, `rectangle`, `putText` ile çizim.
- Ek olarak `argparse`, `csv`, `os.path` (yol çözme) kullanılır. Algılama ve çizim saf bir fonksiyonda toplanır: `qr_isle(frame) -> (frame, veri_listesi)`.
