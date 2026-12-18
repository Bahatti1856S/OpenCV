# Sanal Arka Plan: GrabCut ile kişiyi ayır, arka planı değiştir / bulanıklaştır / grileştir / karart

import cv2 as cv
import numpy as np

# Ayarlar
RESIM = "../../images/kadin.jpg"  # Kişinin olduğu resim
ARKA_PLAN = "../../images/cicek.jpg"  # Mod 1'de kullanılacak yeni arka plan
ITERASYON = 5  # GrabCut iterasyon sayısı, arttıkça daha iyi ama daha yavaş

src = cv.imread(RESIM)

# Resim çok büyükse küçült (GrabCut büyük resimde yavaş çalışır)
h, w = src.shape[:2]
if w > 1000:
    oran = 1000 / w
    src = cv.resize(src, None, fx=oran, fy=oran, interpolation=cv.INTER_CUBIC)
    h, w = src.shape[:2]

# Fare ile kişiyi içine alan dikdörtgeni seç, ENTER ile onayla
r = cv.selectROI("Kisiyi sec", src, False)
cv.destroyAllWindows()

if r[2] == 0 or r[3] == 0:
    # Seçim yapılmadıysa kenarlardan 10 piksel içeride tüm resmi al
    print("Secim yapilmadi, tum resim kullaniliyor")
    rect = (10, 10, w - 20, h - 20)
else:
    rect = (int(r[0]), int(r[1]), int(r[2]), int(r[3]))

mask = np.zeros(src.shape[:2], dtype=np.uint8)
bgdmodel = np.zeros((1, 65), np.float64)
fgdmodel = np.zeros((1, 65), np.float64)

# GrabCut segmentasyonu dikdörtgen modunda, maske bir kez hesaplanır
cv.grabCut(src, mask, rect, bgdmodel, fgdmodel, ITERASYON, mode=cv.GC_INIT_WITH_RECT)

# Kesin ön plan (1) ve muhtemel ön plan (3) beyaz, geri kalanı siyah
mask2 = np.where((mask == 1) + (mask == 3), 255, 0).astype('uint8')

# Kenarları yumuşat: önce genişlet, sonra bulanıklaştır
se = cv.getStructuringElement(cv.MORPH_ELLIPSE, (3, 3))
cv.dilate(mask2, se, mask2)
mask2 = cv.GaussianBlur(mask2, (5, 5), 0)

a = (mask2 / 255.0)[..., None]


def birlestir(arka):
    # Alfa harmanlama: kişi src'den, geri kalan arka plandan
    result = a * (src.astype('float32')) + (1 - a) * (arka.astype('float32'))
    return result.astype(np.uint8)


# 1: Yeni arka plan
background = cv.imread(ARKA_PLAN)
background = cv.resize(background, (w, h))
sonuc1 = birlestir(background)

# 2: Portre modu, arka plan resmin kendisinin güçlü bulanık hali
bulanik = cv.GaussianBlur(src, (0, 0), 15)
sonuc2 = birlestir(bulanik)

# 3: Renkli kişi, gri arka plan
g = cv.cvtColor(src, cv.COLOR_BGR2GRAY)
gri = cv.merge([g, g, g])
sonuc3 = birlestir(gri)

# 4: Sadece kişi, siyah arka plan
siyah = np.zeros_like(src)
sonuc4 = birlestir(siyah)

sonuclar = [sonuc1, sonuc2, sonuc3, sonuc4]
isimler = ["1: Yeni arka plan", "2: Portre modu", "3: Gri arka plan", "4: Siyah arka plan"]

mod = 0  # Gösterilen sonucun sırası (0-3)
n = 0  # Kayıt sayacı
cv.imshow("Maske", mask2)

while True:
    img = sonuclar[mod].copy()
    cv.putText(img, isimler[mod], (10, 25), cv.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    cv.imshow("Sanal Arka Plan", np.hstack([src, img]))

    k = cv.waitKey(0) & 0xff
    if k == 27:
        break
    if k == ord('1'):
        mod = 0
    if k == ord('2'):
        mod = 1
    if k == ord('3'):
        mod = 2
    if k == ord('4'):
        mod = 3
    if k == ord('c'):
        n = n + 1
        cv.imwrite("kayit_%d.jpg" % n, sonuclar[mod])
        print("Kaydedildi: kayit_%d.jpg" % n)

cv.destroyAllWindows()
