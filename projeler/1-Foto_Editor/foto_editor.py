import cv2 as cv
import numpy as np
from matplotlib import pyplot as plt

RESIM = "../../images/manzara.jpg"
MAKS_GENISLIK = 800

mod_adlari = ["normal", "gri", "esitleme", "canny", "sobel", "karakalem"]


def uygula(src, parlaklik, kontrast, bulaniklik, keskin, bilateral, mod):
    dst = cv.convertScaleAbs(src, alpha=kontrast, beta=parlaklik)

    if bilateral == 1:
        dst = cv.bilateralFilter(dst, 0, 100, 20)

    if bulaniklik > 0:
        k = bulaniklik * 4 + 1
        dst = cv.GaussianBlur(dst, (k, k), 0)

    if keskin == 1:
        sharpen_op = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32)
        dst = cv.filter2D(dst, cv.CV_32F, sharpen_op)
        dst = cv.convertScaleAbs(dst)

    if mod == 0:
        return dst

    gray = cv.cvtColor(dst, cv.COLOR_BGR2GRAY)
    if mod == 2:
        gray = cv.equalizeHist(gray)
    if mod == 3:
        gray = cv.Canny(dst, 100, 300)
    if mod == 4:
        x_grad = cv.convertScaleAbs(cv.Sobel(gray, cv.CV_32F, 1, 0))
        y_grad = cv.convertScaleAbs(cv.Sobel(gray, cv.CV_32F, 0, 1))
        gray = cv.convertScaleAbs(cv.add(x_grad, y_grad, dtype=cv.CV_16S))
    if mod == 5:
        ters = cv.bitwise_not(gray)
        blur = cv.GaussianBlur(ters, (21, 21), 0)
        gray = cv.divide(gray, cv.bitwise_not(blur), scale=256)

    return cv.merge([gray, gray, gray])


def histogram_goster(img):
    renkler = ["blue", "green", "red"]
    for i in range(3):
        hist = cv.calcHist([img], [i], None, [256], [0, 256])
        plt.plot(hist, color=renkler[i])
        plt.xlim([0, 256])
    plt.title("Histogram")
    plt.show()


src = cv.imread(RESIM)

h, w = src.shape[:2]
if w > MAKS_GENISLIK:
    src = cv.resize(src, (MAKS_GENISLIK, int(h * MAKS_GENISLIK / w)))

parlaklik = 0
kontrast = 1.0
bulaniklik = 0
keskin = 0
bilateral = 0
mod = 0
sayac = 1

while True:
    sonuc = uygula(src, parlaklik, kontrast, bulaniklik, keskin, bilateral, mod)

    goster = sonuc.copy()
    yazi = "%s p:%d k:%.1f b:%d" % (mod_adlari[mod], parlaklik, kontrast, bulaniklik)
    cv.putText(goster, yazi, (10, 30), cv.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    yazi = "keskin:%d bilateral:%d" % (keskin, bilateral)
    cv.putText(goster, yazi, (10, 60), cv.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

    ust = np.hstack([src, goster])
    y = ust.shape[0]
    pencere = np.zeros((y + 130, ust.shape[1], 3), np.uint8)
    pencere[0:y, :] = ust
    cv.putText(pencere, "1-6: Mod", (10, y + 35), cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    for i in range(6):
        renk = (255, 255, 255)
        if i == mod:
            renk = (0, 255, 0)
        cv.putText(pencere, str(i + 1) + " " + mod_adlari[i], (130 + i * 160, y + 35), cv.FONT_HERSHEY_SIMPLEX, 0.6, renk, 2)
    cv.putText(pencere, "W/S: Parlaklik   E/D: Kontrast   B: Bulaniklik   K: Keskinlestirme   F: Bilateral", (10, y + 75), cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv.putText(pencere, "H: Histogram   R: Sifirla   C: Kaydet   ESC: Cikis", (10, y + 115), cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    cv.imshow("Foto Editor", pencere)

    k = cv.waitKey(0) & 0xff
    if k == 27:
        break
    if k >= ord('1') and k <= ord('6'):
        mod = k - ord('1')
    if k == ord('w'):
        parlaklik = parlaklik + 10
    if k == ord('s'):
        parlaklik = parlaklik - 10
    if k == ord('e'):
        kontrast = kontrast + 0.1
    if k == ord('d') and kontrast > 0.15:
        kontrast = kontrast - 0.1
    if k == ord('b'):
        bulaniklik = (bulaniklik + 1) % 4
    if k == ord('k'):
        keskin = 1 - keskin
    if k == ord('f'):
        bilateral = 1 - bilateral
    if k == ord('h'):
        histogram_goster(sonuc)
    if k == ord('r'):
        parlaklik = 0
        kontrast = 1.0
        bulaniklik = 0
        keskin = 0
        bilateral = 0
        mod = 0
    if k == ord('c'):
        dosya = "kayit_" + str(sayac) + ".jpg"
        cv.imwrite(dosya, sonuc)
        print("kaydedildi:", dosya)
        sayac = sayac + 1

cv.destroyAllWindows()
