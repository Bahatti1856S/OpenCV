import argparse
import os
import time

import cv2 as cv
import numpy as np

# Yollar betiğin konumuna göre çözülür, böylece her klasörden çalışır
BETIK_DIZINI = os.path.dirname(os.path.abspath(__file__))
VARSAYILAN_RESIM = os.path.join(BETIK_DIZINI, "..", "..", "images", "manzara.jpg")
CIKTI_DIZINI = os.path.join(BETIK_DIZINI, "cikti")

PENCERE = "Foto Editor"
MAKS_GENISLIK = 1280  # Yan yana gösterimin toplam genişliği

MOD_ADLARI = ["Normal", "Gri", "Histogram Esitleme", "Canny", "Sobel", "Karakalem"]

# Trackbar adı: (varsayılan, maksimum)
TRACKBARLAR = {
    "Parlaklik": (100, 200),   # 100 = değişiklik yok (beta = deger - 100)
    "Kontrast": (100, 300),    # 100 = 1.0 (alpha = deger / 100)
    "Gauss": (0, 15),          # Çekirdek boyutu = 2*deger + 1
    "Keskinlik": (0, 10),      # 5 = dersteki keskinleştirme çekirdeği
    "Bilateral": (0, 10),      # Kenar koruyan filtre gücü
    "Mod": (0, len(MOD_ADLARI) - 1),
}


def varsayilan_ayarlar():
    return {ad: v[0] for ad, v in TRACKBARLAR.items()}


def gri_to_bgr(gray):
    # Tek kanallı sonucu yan yana birleştirmek için 3 kanala çevirir
    return cv.cvtColor(gray, cv.COLOR_GRAY2BGR)


def uygula(img, ayarlar):
    """Saf işleme hattı: BGR görüntü + ayar sözlüğü -> BGR görüntü. GUI çağrısı yok."""
    a = {**varsayilan_ayarlar(), **ayarlar}
    dst = img.copy()

    # Parlaklık / kontrast: dst = |alpha*src + beta| (201 aritmetik işlemlerin ölçekli hali)
    alpha = a["Kontrast"] / 100.0
    beta = a["Parlaklik"] - 100
    if alpha != 1.0 or beta != 0:
        dst = cv.convertScaleAbs(dst, alpha=alpha, beta=beta)

    # Bilateral filtre: kenarları koruyarak yumuşatır (301/8)
    if a["Bilateral"] > 0:
        s = a["Bilateral"] * 15
        dst = cv.bilateralFilter(dst, 9, s, s)

    # Gauss bulanıklık: çekirdek boyutu tek sayı olmalı
    if a["Gauss"] > 0:
        k = 2 * a["Gauss"] + 1
        dst = cv.GaussianBlur(dst, (k, k), 0)

    # Keskinleştirme: 401/2'deki çekirdeğin güce göre ölçeklenmiş hali (toplamı hep 1)
    if a["Keskinlik"] > 0:
        g = a["Keskinlik"] / 5.0
        sharpen_op = np.array([[0, -g, 0], [-g, 1 + 4 * g, -g], [0, -g, 0]], dtype=np.float32)
        dst = cv.convertScaleAbs(cv.filter2D(dst, cv.CV_32F, sharpen_op))

    mod = a["Mod"]
    if mod == 1:
        # Gri renk uzayı (301/1)
        dst = gri_to_bgr(cv.cvtColor(dst, cv.COLOR_BGR2GRAY))
    elif mod == 2:
        # Histogram eşitleme: sadece parlaklık (Y) kanalı eşitlenir, renkler bozulmaz (301/5)
        ycrcb = cv.cvtColor(dst, cv.COLOR_BGR2YCrCb)
        ycrcb[:, :, 0] = cv.equalizeHist(ycrcb[:, :, 0])
        dst = cv.cvtColor(ycrcb, cv.COLOR_YCrCb2BGR)
    elif mod == 3:
        # Canny kenar tespiti (301/10)
        dst = gri_to_bgr(cv.Canny(dst, 100, 300))
    elif mod == 4:
        # Sobel gradyanı (301/9) + MINMAX normalizasyon (201/8)
        gray = cv.cvtColor(dst, cv.COLOR_BGR2GRAY)
        x_grad = cv.convertScaleAbs(cv.Sobel(gray, cv.CV_32F, 1, 0))
        y_grad = cv.convertScaleAbs(cv.Sobel(gray, cv.CV_32F, 0, 1))
        grad = cv.add(x_grad, y_grad, dtype=cv.CV_16S)
        grad = cv.normalize(np.float32(grad), None, 1.0, 0, cv.NORM_MINMAX)
        dst = gri_to_bgr(np.uint8(grad * 255))
    elif mod == 5:
        # Karakalem: gri / (ters bulanık gri) -> "color dodge" bölme işlemi (201/1 divide)
        gray = cv.cvtColor(dst, cv.COLOR_BGR2GRAY)
        blur = cv.GaussianBlur(255 - gray, (21, 21), 0)
        dst = gri_to_bgr(cv.divide(gray, 255 - blur, scale=256))

    return dst


def kucult(img, maks_genislik):
    # Büyük resmi oranı koruyarak küçültür
    h, w = img.shape[:2]
    if w <= maks_genislik:
        return img
    oran = maks_genislik / w
    return cv.resize(img, (maks_genislik, int(h * oran)), interpolation=cv.INTER_AREA)


def histogram_ciz(img):
    # B, G, R kanallarının histogramını OpenCV ile tuvale çizer (301/4 calcHist)
    h, w = 300, 512
    tuval = np.zeros((h, w, 3), dtype=np.uint8)
    renkler = [(255, 0, 0), (0, 255, 0), (0, 0, 255)]
    for i, renk in enumerate(renkler):
        hist = cv.calcHist([img], [i], None, [256], [0, 256])
        cv.normalize(hist, hist, 0, h - 10, cv.NORM_MINMAX)
        noktalar = np.array([[x * 2, h - int(v[0])] for x, v in enumerate(hist)], dtype=np.int32)
        cv.polylines(tuval, [noktalar], False, renk, 1)
    return tuval


def kaydet(img, onek="sonuc"):
    os.makedirs(CIKTI_DIZINI, exist_ok=True)
    yol = os.path.join(CIKTI_DIZINI, f"{onek}_{time.strftime('%Y%m%d_%H%M%S')}.jpg")
    cv.imwrite(yol, img)
    return yol


def test_modu(src):
    # Pencere açmadan tüm modları sıfırdan farklı ayarlarla çalıştırır
    src = kucult(src, MAKS_GENISLIK // 2)
    os.makedirs(CIKTI_DIZINI, exist_ok=True)
    ayar = {"Parlaklik": 120, "Kontrast": 130, "Gauss": 2, "Keskinlik": 5, "Bilateral": 3}
    for mod, ad in enumerate(MOD_ADLARI):
        dst = uygula(src, {**ayar, "Mod": mod})
        assert dst.shape == src.shape and dst.dtype == np.uint8, f"Mod {mod} hatali cikti"
        yol = os.path.join(CIKTI_DIZINI, f"test_mod{mod}.jpg")
        assert cv.imwrite(yol, dst), f"{yol} yazilamadi"
        print(f"mod {mod} ({ad}): {dst.shape} -> {yol}")
    # Varsayılan ayarlar görüntüyü değiştirmemeli
    assert np.array_equal(uygula(src, varsayilan_ayarlar()), src)
    print("OK")


def ayarlari_oku():
    return {ad: cv.getTrackbarPos(ad, PENCERE) for ad in TRACKBARLAR}


def sifirla():
    for ad, (varsayilan, _) in TRACKBARLAR.items():
        cv.setTrackbarPos(ad, PENCERE, varsayilan)


def editor(src):
    onizleme = kucult(src, MAKS_GENISLIK // 2)  # Canlı işlem küçük kopyada yapılır (hız için)
    cv.namedWindow(PENCERE, cv.WINDOW_AUTOSIZE)
    for ad, (varsayilan, maks) in TRACKBARLAR.items():
        cv.createTrackbar(ad, PENCERE, varsayilan, maks, lambda _: None)

    print("Tuslar: s = kaydet, h = histogram, r = sifirla, ESC = cikis")
    onceki, sonuc = None, onizleme
    while True:
        ayarlar = ayarlari_oku()
        if ayarlar != onceki:  # Sadece ayar değişince yeniden hesapla
            sonuc = uygula(onizleme, ayarlar)
            yan_yana = np.hstack([onizleme, sonuc])
            cv.putText(yan_yana, MOD_ADLARI[ayarlar["Mod"]], (onizleme.shape[1] + 10, 30),
                       cv.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            cv.imshow(PENCERE, yan_yana)
            onceki = ayarlar

        tus = cv.waitKey(30) & 0xFF
        if tus == 27:  # ESC
            break
        elif tus == ord("s"):
            # Kayıt tam çözünürlüklü orijinal üzerinde yapılır
            print("Kaydedildi:", kaydet(uygula(src, ayarlar)))
        elif tus == ord("h"):
            cv.imshow("Histogram", histogram_ciz(sonuc))
        elif tus == ord("r"):
            sifirla()
    cv.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser(description="Trackbar kontrollu canli foto editor")
    parser.add_argument("resim", nargs="?", default=VARSAYILAN_RESIM, help="Duzenlenecek resim yolu")
    parser.add_argument("--test", action="store_true", help="Pencere acmadan tum modlari test et")
    args = parser.parse_args()

    src = cv.imread(args.resim)
    if src is None:
        parser.error(f"Resim okunamadi: {args.resim}")

    if args.test:
        test_modu(src)
    else:
        editor(src)


if __name__ == "__main__":
    main()
