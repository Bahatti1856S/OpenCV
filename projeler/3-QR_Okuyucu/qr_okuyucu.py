import argparse
import csv
import os
import time
from datetime import datetime

import cv2 as cv
import numpy as np

# Tum yollar bu dosyanin konumuna gore cozulur (hangi klasorden calistirilirsa calistirilsin)
KLASOR = os.path.dirname(os.path.abspath(__file__))
VARSAYILAN_RESIM = os.path.join(KLASOR, "..", "..", "images", "qr.png")
CIKTI_KLASORU = os.path.join(KLASOR, "cikti")
CSV_YOLU = os.path.join(KLASOR, "okunanlar.csv")

RESIM_UZANTILARI = (".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tif", ".tiff")

# Dedektor bir kez olusturulur, her karede tekrar kullanilir
qrcoder = cv.QRCodeDetector()


def url_mi(veri):
    # Veri bir web adresine benziyor mu?
    v = veri.strip().lower()
    return v.startswith(("http://", "https://", "www."))


def qr_isle(frame):
    """Karedeki QR kodlari bulur, cizer ve cozulen verilerin listesini dondurur."""
    sonuc = frame.copy()
    gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY) if frame.ndim == 3 else frame
    veriler, noktalar = [], []

    # Once birden fazla kodu ayni anda okumayi dene
    try:
        ok, bilgiler, pts, _ = qrcoder.detectAndDecodeMulti(gray)
        if ok and pts is not None:
            veriler = list(bilgiler)
            noktalar = list(pts)
    except cv.error:
        pass

    # Coklu okuma basarisizsa tekli okumaya don
    if not any(veriler):
        data, pts, _ = qrcoder.detectAndDecode(gray)
        if pts is not None:
            veriler = [data]
            noktalar = [pts.reshape(-1, 2)]

    bulunanlar = []
    for veri, pts in zip(veriler, noktalar):
        kose = np.int32(pts).reshape(-1, 1, 2)
        renk = (0, 255, 0) if veri else (0, 0, 255)  # cozulduyse yesil, cozulemediyse kirmizi
        cv.polylines(sonuc, [kose], True, renk, 2, cv.LINE_AA)  # QR etrafina cokgen

        etiket = veri if veri else "(okunamadi)"
        if veri and url_mi(veri):
            etiket = "URL: " + veri
        if len(etiket) > 50:
            etiket = etiket[:47] + "..."

        # Metni kodun ustune, okunakli olsun diye arka plan kutusuyla yaz
        x = int(kose[:, 0, 0].min())
        y = max(int(kose[:, 0, 1].min()) - 10, 20)
        olcek = 0.6
        (w, h), _ = cv.getTextSize(etiket, cv.FONT_HERSHEY_SIMPLEX, olcek, 2)
        if w + 6 > sonuc.shape[1]:  # resimden genisse yaziyi kucult
            olcek *= (sonuc.shape[1] - 6) / (w + 6)
            (w, h), _ = cv.getTextSize(etiket, cv.FONT_HERSHEY_SIMPLEX, olcek, 1)
        x = max(0, min(x, sonuc.shape[1] - w - 6))  # yazi sag kenardan tasmasin
        kalinlik = 2 if olcek >= 0.5 else 1
        cv.rectangle(sonuc, (x, y - h - 6), (x + w + 6, y + 4), (0, 0, 0), -1)
        cv.putText(sonuc, etiket, (x + 3, y), cv.FONT_HERSHEY_SIMPLEX, olcek, renk, kalinlik, cv.LINE_AA)

        if veri:
            bulunanlar.append(veri)

    return sonuc, bulunanlar


def csv_ekle(veri):
    # Yeni veriyi zaman damgasiyla CSV'ye ekle (dosya yoksa baslik yaz)
    yeni_dosya = not os.path.exists(CSV_YOLU)
    with open(CSV_YOLU, "a", newline="", encoding="utf-8") as f:
        yazici = csv.writer(f)
        if yeni_dosya:
            yazici.writerow(["zaman", "veri"])
        yazici.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), veri])


def yeni_verileri_kaydet(veriler, gorulenler):
    # Daha once gorulmemis verileri yazdir ve CSV'ye ekle (tekrar spam yok)
    for veri in veriler:
        if veri not in gorulenler:
            gorulenler.add(veri)
            tur = "URL" if url_mi(veri) else "Metin"
            print(f"[YENI] ({tur}) {veri}")
            csv_ekle(veri)


def goruntu_kaydet(frame, onek="qr"):
    os.makedirs(CIKTI_KLASORU, exist_ok=True)
    yol = os.path.join(CIKTI_KLASORU, f"{onek}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
    cv.imwrite(yol, frame)
    print("Kaydedildi:", yol)
    return yol


def yol_coz(yol):
    # Goreli yol once calisma klasorune, bulunamazsa script klasorune gore aranir
    if os.path.isabs(yol) or os.path.exists(yol):
        return yol
    return os.path.join(KLASOR, yol)


def resim_modu(yol, gorulenler):
    src = cv.imread(yol)
    if src is None:
        print("Resim okunamadi:", yol)
        return 1
    sonuc, veriler = qr_isle(src)
    yeni_verileri_kaydet(veriler, gorulenler)
    if not veriler:
        print("QR kod bulunamadi.")
    cv.imshow("QR Okuyucu", sonuc)
    while True:
        key = cv.waitKey(0) & 0xFF
        if key == ord("s"):
            goruntu_kaydet(sonuc)
            continue
        break  # baska herhangi bir tus (ESC dahil) cikar
    cv.destroyAllWindows()
    return 0


def video_modu(kaynak, gorulenler):
    capture = cv.VideoCapture(kaynak)  # 0 = dahili kamera, ya da video dosyasi
    if not capture.isOpened():
        print("Kaynak acilamadi:", kaynak)
        return 1

    onceki = time.time()
    fps = 0.0
    while True:
        ret, frame = capture.read()
        if ret != True:  # video bitti ya da kamera kare vermedi
            break

        sonuc, veriler = qr_isle(frame)
        yeni_verileri_kaydet(veriler, gorulenler)

        # FPS hesapla (yumusatilmis)
        simdi = time.time()
        anlik = 1.0 / max(simdi - onceki, 1e-6)
        onceki = simdi
        fps = anlik if fps == 0 else 0.9 * fps + 0.1 * anlik
        cv.putText(sonuc, f"FPS: {fps:.1f}", (10, 30), cv.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        cv.putText(sonuc, f"Okunan: {len(gorulenler)}  [s] kaydet [c] temizle [ESC] cik",
                   (10, sonuc.shape[0] - 10), cv.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        cv.imshow("QR Okuyucu", sonuc)
        key = cv.waitKey(1) & 0xFF
        if key == 27:  # ESC
            break
        elif key == ord("s"):
            goruntu_kaydet(sonuc)
        elif key == ord("c"):
            gorulenler.clear()
            print("Gorulenler listesi temizlendi.")

    capture.release()
    cv.destroyAllWindows()
    return 0


def test_modu():
    # Pencere acmadan images/qr.png uzerinde calisir
    yol = os.path.normpath(VARSAYILAN_RESIM)
    src = cv.imread(yol)
    assert src is not None, f"Test resmi okunamadi: {yol}"
    sonuc, veriler = qr_isle(src)
    assert len(veriler) >= 1, "Test resminde QR kod cozulemedi"
    gorulenler = set()
    yeni_verileri_kaydet(veriler, gorulenler)
    goruntu_kaydet(sonuc, "test")
    print("Cozulen veriler:", veriler)
    print("CSV:", CSV_YOLU)
    print("OK")
    return 0


def main():
    parser = argparse.ArgumentParser(description="OpenCV ile QR kod okuyucu")
    parser.add_argument("--kaynak", default="0",
                        help="0 = webcam (varsayilan), ya da resim/video dosya yolu")
    parser.add_argument("--test", action="store_true",
                        help="images/qr.png uzerinde pencere acmadan test et")
    args = parser.parse_args()

    if args.test:
        return test_modu()

    gorulenler = set()
    if args.kaynak.isdigit():
        return video_modu(int(args.kaynak), gorulenler)

    yol = yol_coz(args.kaynak)
    if not os.path.exists(yol):
        print("Dosya bulunamadi:", yol)
        return 1
    if yol.lower().endswith(RESIM_UZANTILARI):
        return resim_modu(yol, gorulenler)
    return video_modu(yol, gorulenler)


if __name__ == "__main__":
    raise SystemExit(main())
