# 3 - QR Okuyucu

Kamera, resim veya video üzerinden QR kod okuyan küçük bir OpenCV projesi.

## Ne yapar?
- `cv.QRCodeDetector` ve `detectAndDecode` ile karedeki QR kodu bulur ve içindeki veriyi okur (tek kod).
- Kodun etrafına `drawContours` ile çerçeve çizer, veriyi kodun üstüne yazar (40 karakterden uzunsa kesilir). Okunan kod yeşil, bulunup okunamayan kod kırmızı çizilir.
- Daha önce görülmemiş her veriyi konsola yazar ve `okunanlar.txt` dosyasına sıra numarasıyla ekler. Aynı veri tekrar yazılmaz.

## Ayarlar
Ayarlar dosyanın başındaki değişkenlerle değiştirilir:
- `KAYNAK = 0` : dahili kamera. Resim için `"../../images/qr.png"`, video için `"../../videos/x.mp4"` yazılabilir. `.png` veya `.jpg` ile biterse resim modu çalışır, sonuç gösterilir ve bir tuşa basılması beklenir.
- `DOSYA = "okunanlar.txt"` : okunan verilerin yazıldığı dosya.

## Çalıştırma
Script kendi klasöründen çalıştırılır (yollar göreli):
```bash
cd projeler/3-QR_Okuyucu
python qr_okuyucu.py
```

## Tuşlar (kamera / video modu)
| Tuş | İşlev |
|-----|-------|
| `c` | Anlık görüntüyü `kayit_1.png`, `kayit_2.png` ... olarak kaydeder |
| `ESC` | Çıkış |

## Kullanılan dersler
- `501/QR_Kodu_Algilama.py`: `QRCodeDetector`, `detectAndDecode`, `drawContours` ile çerçeve çizme.
- `201/10-Video_Okuma_Yazma.py`, `201/14-Video_Okuma_Yazma_2.py`: `VideoCapture`, kare okuma döngüsü, ESC ile çıkış.
- `201/12-Geometrik_Sekiller_Cizme.py`: `putText` ile yazı yazma.
