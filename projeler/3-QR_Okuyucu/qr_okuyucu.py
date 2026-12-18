import cv2 as cv
import numpy as np

# Ayarlar
KAYNAK = 0  # 0 = dahili kamera, resim icin "../../images/qr.png", video icin "../../videos/x.mp4"
DOSYA = "okunanlar.txt"  # okunan QR verileri bu dosyaya eklenir

qrcoder = cv.QRCodeDetector()  # QR kod dedektoru bir kez olusturuluyor
gorulenler = []  # daha once okunan veriler (ayni veri tekrar yazilmasin)


def qr_bul(frame):
    gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
    data, points, straight_qrcode = qrcoder.detectAndDecode(gray)  # QR kodu bul ve icindeki veriyi oku

    result = np.copy(frame)
    if points is not None:  # QR kod bulunduysa ciz
        if data != "":
            renk = (0, 255, 0)  # okunduysa yesil
            yazi = data
        else:
            renk = (0, 0, 255)  # bulundu ama okunamadiysa kirmizi
            yazi = "okunamadi"
        if len(yazi) > 40:  # uzun veriyi kes
            yazi = yazi[:40] + "..."

        cv.drawContours(result, [np.int32(points)], 0, renk, 2)  # QR kodun etrafina cerceve
        x = int(points[0][0][0])
        y = int(points[0][0][1]) - 10
        if y < 20:
            y = 20
        cv.putText(result, yazi, (x, y), cv.FONT_HERSHEY_SIMPLEX, 0.6, renk, 2)
    return result, data


def kaydet(data):
    if data != "" and data not in gorulenler:  # yeni veri geldiyse
        gorulenler.append(data)
        print("%d. QR kod: %s" % (len(gorulenler), data))
        with open(DOSYA, "a") as f:
            f.write("%d - %s\n" % (len(gorulenler), data))


if KAYNAK != 0 and (KAYNAK[-4:] == ".png" or KAYNAK[-4:] == ".jpg"):
    # Resim modu
    src = cv.imread(KAYNAK)
    if src is None:
        print("Resim okunamadi:", KAYNAK)
    else:
        result, data = qr_bul(src)
        kaydet(data)
        if data == "":
            print("QR kod okunamadi")
        cv.imshow("QR Okuyucu", result)
        cv.waitKey(0)
        cv.destroyAllWindows()
else:
    # Kamera / video modu
    capture = cv.VideoCapture(KAYNAK)
    sayac = 1  # kayit dosyalari icin sayac
    while True:
        ret, frame = capture.read()
        if ret != True:  # video bitti ya da kamera goruntu vermedi
            break

        result, data = qr_bul(frame)
        kaydet(data)

        cv.putText(result, "Okunan: %d  [c] kaydet [ESC] cikis" % len(gorulenler),
                   (10, result.shape[0] - 10), cv.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv.imshow("QR Okuyucu", result)

        k = cv.waitKey(10) & 0xff
        if k == 27:  # ESC ile cik
            break
        if k == ord('c'):  # anlik goruntuyu kaydet
            cv.imwrite("kayit_%d.png" % sayac, result)
            print("Kaydedildi: kayit_%d.png" % sayac)
            sayac = sayac + 1

    capture.release()
    cv.destroyAllWindows()
